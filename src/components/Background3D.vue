<template>
  <div class="bg-3d-root" ref="containerRef" aria-hidden="true"></div>
</template>

<script setup>
import { ref, onMounted, onUnmounted } from 'vue'
import * as THREE from 'three'
import { GLTFLoader } from 'three/examples/jsm/loaders/GLTFLoader'

const containerRef = ref(null)
let renderer, scene, camera, animationId
let fruitGroup
let tealGrid, tealGridBasePositions

// All available fruit models in the models directory
const MODEL_FILES = [
  'Apple.glb',
  'AVOCADO.glb',
  'Banana Bundle.glb',
  'Banana Peeled.glb',
  'Banana.glb',
  'Cherry.glb',
  'Cool Bannana Guy.glb',
  'Grapefruit.glb',
  'Kiwi.glb',
  'Pineapple.glb',
  'Strawberries.glb',
  'Apple green.glb',
  'TIME HOTEL 3.03.glb',
]

// Try multiple path candidates for robustness
function getModelPaths(filename) {
  return [
    `/models/${filename}`,
    `/src/public/models/${filename}`,
    `/public/models/${filename}`,
  ]
}

function centerAndScale(object, targetSize = 1.4) {
  const box = new THREE.Box3().setFromObject(object)
  const size = new THREE.Vector3()
  box.getSize(size)
  const maxDim = Math.max(size.x, size.y, size.z)
  if (maxDim > 0) {
    const scale = targetSize / maxDim
    object.scale.multiplyScalar(scale)
  }
  // center
  const center = new THREE.Vector3()
  box.getCenter(center)
  object.position.sub(center)
}

function makePlaceholderFruit(color = 0xff6b6b) {
  const g = new THREE.Group()
  const body = new THREE.Mesh(
    new THREE.SphereGeometry(0.7, 28, 28),
    new THREE.MeshStandardMaterial({ 
      color, 
      roughness: 0.5,
      emissive: color,
      emissiveIntensity: 0.2
    })
  )
  body.scale.set(1, 0.95, 1)
  g.add(body)
  const stem = new THREE.Mesh(
    new THREE.CylinderGeometry(0.05, 0.08, 0.35, 8),
    new THREE.MeshStandardMaterial({ color: 0x4b2e07 })
  )
  stem.position.set(0, 0.7, 0)
  stem.rotation.x = Math.PI * 0.15
  g.add(stem)
  return g
}

onMounted(() => {
  const container = containerRef.value
  if (!container) return

  scene = new THREE.Scene()
  scene.fog = new THREE.FogExp2(0x071026, 0.03) // Reduced fog density for better visibility

  const w = container.clientWidth || window.innerWidth
  const h = container.clientHeight || window.innerHeight
  camera = new THREE.PerspectiveCamera(45, w / h, 0.1, 120) // Slightly wider FOV
  camera.position.set(0, 2.2, 7) // Slightly higher and further for better view

  renderer = new THREE.WebGLRenderer({ antialias: true, alpha: true })
  renderer.setPixelRatio(Math.min(window.devicePixelRatio, 2))
  renderer.setSize(w, h)
  renderer.outputColorSpace = THREE.SRGBColorSpace || THREE.LinearSRGBColorSpace
  container.appendChild(renderer.domElement)

  // Lighting - enhanced for better fruit visibility
  const hemi = new THREE.HemisphereLight(0xffffff, 0x080820, 1.1)
  scene.add(hemi)
  const key = new THREE.DirectionalLight(0xffffff, 1.2)
  key.position.set(6, 8, 2)
  scene.add(key)
  const rim = new THREE.DirectionalLight(0xa6d6ff, 0.4)
  rim.position.set(-5, 4, -6)
  scene.add(rim)
  // Additional fill light for better visibility
  const fill = new THREE.DirectionalLight(0xffffff, 0.5)
  fill.position.set(-3, 5, 5)
  scene.add(fill)

  // ground plane and subtle grid
  const plane = new THREE.Mesh(
    new THREE.PlaneGeometry(60, 60),
    new THREE.MeshStandardMaterial({ color: 0x041126, roughness: 1, metalness: 0, opacity: 0.35, transparent: true })
  )
  plane.rotation.x = -Math.PI / 2
  plane.position.y = -1.5
  scene.add(plane)

  const grid = new THREE.GridHelper(40, 80, 0x223144, 0x0b1220)
  grid.position.y = -1.49
  grid.material.opacity = 0.06
  grid.material.transparent = true
  scene.add(grid)

  // create wavy parabolic grid with small continuous parabolas from left to right
  function createWavyParabolicGrid(size = 40, horizontalLines = 50, pointsPerLine = 200, color = 0x05849a) {
    const vertices = []
    const baseY = -1.48
    
    // Store flat grid positions (parabolas and waves will be calculated in animation)
    // Create horizontal grid lines
    for (let lineIdx = 0; lineIdx <= horizontalLines; lineIdx++) {
      const z = -size / 2 + (lineIdx / horizontalLines) * size
      
      for (let pointIdx = 0; pointIdx < pointsPerLine; pointIdx++) {
        const x = -size / 2 + (pointIdx / (pointsPerLine - 1)) * size
        // Store flat position - parabola and wave will be added in animation
        vertices.push(x, baseY, z)
      }
    }
    
    // Create vertical grid lines
    const verticalLines = 40
    for (let lineIdx = 0; lineIdx <= verticalLines; lineIdx++) {
      const x = -size / 2 + (lineIdx / verticalLines) * size
      
      for (let pointIdx = 0; pointIdx < pointsPerLine; pointIdx++) {
        const z = -size / 2 + (pointIdx / (pointsPerLine - 1)) * size
        // Store flat position - parabola and wave will be added in animation
        vertices.push(x, baseY, z)
      }
    }
    
    const geometry = new THREE.BufferGeometry()
    geometry.setAttribute('position', new THREE.Float32BufferAttribute(vertices, 3))
    
    // Create line segments for grid lines
    const indices = []
    const horizontalLinesCount = horizontalLines + 1
    const verticalLinesCount = verticalLines + 1
    
    // Horizontal lines indices (small parabolas going left to right)
    for (let i = 0; i < horizontalLinesCount; i++) {
      const startIdx = i * pointsPerLine
      for (let j = 0; j < pointsPerLine - 1; j++) {
        indices.push(startIdx + j, startIdx + j + 1)
      }
    }
    
    // Vertical lines indices
    const verticalStartIdx = horizontalLinesCount * pointsPerLine
    for (let i = 0; i < verticalLinesCount; i++) {
      const startIdx = verticalStartIdx + i * pointsPerLine
      for (let j = 0; j < pointsPerLine - 1; j++) {
        indices.push(startIdx + j, startIdx + j + 1)
      }
    }
    
    geometry.setIndex(indices)
    
    const material = new THREE.LineBasicMaterial({
      color: color,
      opacity: 0.18,
      transparent: true
    })
    
    return new THREE.LineSegments(geometry, material)
  }
  
  tealGrid = createWavyParabolicGrid(40, 50, 200, 0x05849a)
  scene.add(tealGrid)
  
  // cache base positions for wave animation
  if (tealGrid.geometry && tealGrid.geometry.attributes && tealGrid.geometry.attributes.position) {
    const posAttr = tealGrid.geometry.attributes.position
    tealGridBasePositions = new Float32Array(posAttr.array.length)
    tealGridBasePositions.set(posAttr.array)
  }

  fruitGroup = new THREE.Group()
  scene.add(fruitGroup)

  // particle field - reduced for better fruit visibility
  const pCount = 150
  const positions = new Float32Array(pCount * 3)
  for (let i = 0; i < pCount; i++) {
    positions[i * 3 + 0] = (Math.random() - 0.5) * 30
    positions[i * 3 + 1] = Math.random() * 8 - 1
    positions[i * 3 + 2] = (Math.random() - 0.5) * 20
  }
  const pg = new THREE.BufferGeometry()
  pg.setAttribute('position', new THREE.BufferAttribute(positions, 3))
  const pm = new THREE.PointsMaterial({ size: 0.05, transparent: true, opacity: 0.50 })
  const points = new THREE.Points(pg, pm)
  scene.add(points)

  // Load models using GLTFLoader
  const loader = new GLTFLoader()

  function tryLoadPaths(paths, onSuccess, onFail, idx = 0) {
    if (idx >= paths.length) return onFail()
    loader.load(
      paths[idx],
      (gltf) => onSuccess(gltf),
      undefined,
      () => tryLoadPaths(paths, onSuccess, onFail, idx + 1)
    )
  }

  // attempt to load each model file and store the scene
  const modelPromises = MODEL_FILES.map((filename) => new Promise((res) => {
    tryLoadPaths(
      getModelPaths(filename),
      (gltf) => {
        const root = gltf.scene || gltf.scenes?.[0]
        if (!root) return res({ filename, object: null })
        // center & normalize size so different models sit well together
        centerAndScale(root, 1.1)
        res({ filename, object: root })
      },
      () => res({ filename, object: null })
    )
  }))

  Promise.all(modelPromises).then((results) => {
    const available = results.filter(r => r.object)
    // if none loaded, we will fallback to placeholders
    if (available.length === 0) {
      console.warn('No fruit models found — using placeholders. Place .glb models under /public/models/')
    } else {
      console.log(`Successfully loaded ${available.length} fruit models`)
    }

    const palette = [0xff5a5a, 0xffb84d, 0xffe36b, 0x8ddf6b, 0x7ad0ff]

    // Create fruits: use each available fruit 2-3 times for medium count
    const fruitInstances = []
    
    if (available.length > 0) {
      // For each available fruit model, create 2-3 instances
      available.forEach(({ object }) => {
        const instancesPerFruit = 2 + Math.floor(Math.random() * 2) // 2 or 3 instances
        for (let i = 0; i < instancesPerFruit; i++) {
          fruitInstances.push(object.clone(true))
        }
      })
    } else {
      // Fallback: create placeholders if no models loaded
      const placeholderCount = 12
      for (let i = 0; i < placeholderCount; i++) {
        fruitInstances.push(makePlaceholderFruit(palette[Math.floor(Math.random() * palette.length)]))
      }
    }

    // Shuffle the array for random distribution
    for (let i = fruitInstances.length - 1; i > 0; i--) {
      const j = Math.floor(Math.random() * (i + 1));
      [fruitInstances[i], fruitInstances[j]] = [fruitInstances[j], fruitInstances[i]]
    }

    console.log(`Creating ${fruitInstances.length} fruit instances`)

    // Add fruits to scene with better visibility settings
    fruitInstances.forEach((instance) => {
      // Better distribution in scene
      instance.position.set(
        (Math.random() - 0.5) * 14, // Wider spread
        Math.random() * 4 + 0.5, // Higher up, more visible range
        (Math.random() - 0.5) * 10 // Deeper spread
      )
      instance.rotation.set(
        Math.random() * 0.6 - 0.3,
        Math.random() * Math.PI * 2,
        Math.random() * 0.6 - 0.3
      )
      // Larger scale for better visibility (1.2 to 1.8)
      const s = 1.2 + Math.random() * 0.6
      instance.scale.multiplyScalar(s)
      
      // Enhance material properties for better visibility
      instance.traverse((child) => {
        if (child.isMesh) {
          if (child.material) {
            // Increase emissive for better visibility in dark scenes
            if (Array.isArray(child.material)) {
              child.material.forEach(mat => {
                if (mat.emissive) mat.emissive.multiplyScalar(1.3)
                if (mat.roughness !== undefined) mat.roughness = Math.max(0.3, mat.roughness * 0.8)
              })
            } else {
              if (child.material.emissive) child.material.emissive.multiplyScalar(1.3)
              if (child.material.roughness !== undefined) child.material.roughness = Math.max(0.3, child.material.roughness * 0.8)
            }
          }
        }
      })
      
      instance.userData = {
        floatOffset: Math.random() * Math.PI * 2,
        floatSpeed: 0.2 + Math.random() * 0.8,
        rotSpeed: (Math.random() * 0.6 + 0.05) * (Math.random() > 0.5 ? 1 : -1),
      }

      fruitGroup.add(instance)
    })
  })

  // mouse parallax
  const mouse = { x: 0, y: 0 }
  function onMouseMove(e) {
    mouse.x = (e.clientX / window.innerWidth) * 2 - 1
    mouse.y = -(e.clientY / window.innerHeight) * 2 + 1
  }
  window.addEventListener('mousemove', onMouseMove)

  // resize
  function onResize() {
    const W = container.clientWidth || window.innerWidth
    const H = container.clientHeight || window.innerHeight
    camera.aspect = W / H
    camera.updateProjectionMatrix()
    renderer.setSize(W, H)
  }
  window.addEventListener('resize', onResize)

  // animation
  const clock = new THREE.Clock()
  function animate() {
    const t = clock.getElapsedTime()
    fruitGroup.children.forEach((child) => {
      const ud = child.userData
      child.position.y += Math.sin(t * ud.floatSpeed + ud.floatOffset) * 0.002
      child.rotation.y += ud.rotSpeed * 0.01
      child.rotation.x += ud.rotSpeed * 0.004
    })

    // gentle parallax
    const targetX = mouse.x * 0.4
    const targetY = mouse.y * 0.2
    fruitGroup.rotation.x += (targetY - fruitGroup.rotation.x) * 0.04
    fruitGroup.rotation.y += (targetX - fruitGroup.rotation.y) * 0.04

    // camera subtle bob
    camera.position.y = 2.2 + Math.sin(t * 0.25) * 0.05

    // animate wavy parabolic grid - small continuous parabolas from left to right with wave motion
    if (tealGrid && tealGrid.geometry && tealGrid.geometry.attributes && tealGrid.geometry.attributes.position && tealGridBasePositions) {
      const posAttr = tealGrid.geometry.attributes.position
      const arr = posAttr.array
      
      // Parabola parameters
      const parabolaWidth = 2.5 // Width of each small parabola
      const parabolaHeight = 0.18 // Height of each parabola
      const size = 40 // Grid size
      
      // Wave parameters for flowing motion
      const waveSpeed = 1.2 // Speed of wave travel
      const waveFrequency = 0.35 // Frequency of waves
      const verticalWaveAmp = 0.06 // Vertical wave amplitude
      const horizontalWaveAmp = 0.04 // Horizontal wave amplitude for lateral movement
      
      for (let i = 0; i < arr.length; i += 3) {
        const baseX = tealGridBasePositions[i + 0]
        const baseY = tealGridBasePositions[i + 1]
        const baseZ = tealGridBasePositions[i + 2]
        
        // Calculate small continuous parabolas along X axis (left to right)
        // Each parabola is centered at multiples of parabolaWidth
        // Add phase offset for flowing parabolas
        const phaseOffset = t * 0.5
        const localX = (((baseX + size / 2 + phaseOffset) % parabolaWidth) - parabolaWidth / 2)
        // Normalize localX to -1 to 1 range for parabola calculation
        const normalizedX = localX / (parabolaWidth / 2)
        // Parabolic curve: y = -x^2 (inverted parabola, creating valleys)
        // Clamp to prevent discontinuities
        const clampedX = Math.max(-1, Math.min(1, normalizedX))
        const parabolaY = -(clampedX * clampedX) * parabolaHeight
        
        // Traveling wave from left to right (along X axis) - creates flowing motion
        const travelingWave = Math.sin((baseX * waveFrequency) + (t * waveSpeed)) * verticalWaveAmp
        
        // Perpendicular wave (along Z axis) for more complex wavy pattern
        const perpendicularWave = Math.cos((baseZ * waveFrequency * 0.6) + (t * waveSpeed * 0.7)) * verticalWaveAmp * 0.4
        
        // Combined wave effect on top of parabola
        const waveY = travelingWave + perpendicularWave
        
        // Lateral wave motion for extra waviness (slight X/Z movement)
        const lateralWaveX = Math.sin(baseZ * 0.25 + t * 0.6) * horizontalWaveAmp
        const lateralWaveZ = Math.cos(baseX * 0.2 + t * 0.8) * horizontalWaveAmp * 0.6
        
        // Final position: base Y + parabola + waves
        arr[i + 0] = baseX + lateralWaveX
        arr[i + 1] = baseY + parabolaY + waveY
        arr[i + 2] = baseZ + lateralWaveZ
      }
      posAttr.needsUpdate = true
    }

    renderer.render(scene, camera)
    animationId = requestAnimationFrame(animate)
  }

  animate()

  onUnmounted(() => {
    cancelAnimationFrame(animationId)
    window.removeEventListener('resize', onResize)
    window.removeEventListener('mousemove', onMouseMove)
    try { renderer.dispose() } catch (e) {}
    scene = null
  })
})
</script>

<style scoped>
.bg-3d-root {
  position: fixed;
  inset: 0;
  z-index: -1;
  pointer-events: none;
  width: 100vw;
  height: 100vh;
  background: linear-gradient(180deg, #071029 0%, #061024 50%, #07122b 100%);
  overflow: hidden;
}
</style>