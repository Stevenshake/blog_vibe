<template>
  <div class="article-editor">
    <h1>{{ isEdit ? 'Edit Article' : 'New Article' }}</h1>

    <form @submit.prevent="saveArticle">
      <div class="form-group">
        <label for="title">Title</label>
        <input 
          type="text" 
          id="title" 
          v-model="form.title" 
          required
          placeholder="Article title"
        />
      </div>

      <div class="form-group">
        <label for="slug">Slug (URL)</label>
        <input 
          type="text" 
          id="slug" 
          v-model="form.slug" 
          placeholder="article-url-slug"
        />
        <small style="color: #666;">Leave empty to auto-generate from title</small>
      </div>

      <div class="form-group">
        <label for="banner">Banner Image</label>
        <div 
          class="dropzone"
          @dragover.prevent="isDragOver = true"
          @dragleave.prevent="isDragOver = false"
          @drop.prevent="handleBannerDrop"
          @click="$refs.bannerInput.click()"
        >
          <p v-if="!form.bannerFile && !form.existingBanner">
            Drag & drop banner image here or click to select
          </p>
          <img 
            v-else-if="form.bannerPreview || form.existingBanner" 
            :src="form.bannerPreview || `/articles/${form.existingBanner}`" 
            alt="Banner preview"
            style="max-width: 100%; max-height: 200px; object-fit: cover;"
          />
          <p v-if="form.bannerFile" style="margin-top: 0.5rem; color: #27ae60;">
            Selected: {{ form.bannerFile.name }}
          </p>
        </div>
        <input 
          ref="bannerInput"
          type="file" 
          accept="image/*"
          @change="handleBannerSelect"
          style="display: none;"
        />
        <button 
          v-if="form.existingBanner || form.bannerFile" 
          type="button" 
          @click="removeBanner"
          class="btn btn-danger"
          style="margin-top: 0.5rem;"
        >
          Remove Banner
        </button>
      </div>

      <div class="form-group">
        <label for="content">Content (Markdown)</label>
        <textarea 
          id="content" 
          v-model="form.content" 
          required
          placeholder="Write your article in Markdown..."
          rows="20"
        ></textarea>
      </div>

      <!-- Gallery Section -->
      <div class="form-group">
        <label>Gallery Images</label>
        <div 
          class="dropzone"
          @dragover.prevent="isGalleryDragOver = true"
          @dragleave.prevent="isGalleryDragOver = false"
          @drop.prevent="handleGalleryDrop"
          @click="$refs.galleryInput.click()"
        >
          <p>Drag & drop gallery images here or click to select</p>
          <p style="color: #666; font-size: 0.9rem;">Multiple images can be selected</p>
        </div>
        <input 
          ref="galleryInput"
          type="file" 
          accept="image/*"
          multiple
          @change="handleGallerySelect"
          style="display: none;"
        />

        <!-- Gallery Preview with Drag & Drop Reordering -->
        <div class="gallery-preview" v-if="galleryImages.length > 0 || existingGallery.length > 0">
          <div 
            v-for="(image, index) in allGalleryImages" 
            :key="image.key"
            class="gallery-preview-item"
            draggable
            @dragstart="onGalleryDragStart($event, index)"
            @dragover="onGalleryDragOver($event)"
            @drop="onGalleryDrop($event, index)"
          >
            <img :src="image.src" alt="Gallery preview" />
            <button 
              type="button" 
              @click="removeGalleryImage(index, image.isExisting)"
              class="remove-btn"
            >
              ×
            </button>
          </div>
        </div>
      </div>

      <div class="form-actions" style="margin-top: 2rem;">
        <button type="submit" class="btn btn-primary" :disabled="saving">
          {{ saving ? 'Saving...' : (isEdit ? 'Update Article' : 'Create Article') }}
        </button>
        <router-link to="/admin" class="btn btn-secondary" style="margin-left: 1rem;">
          Cancel
        </router-link>
      </div>
    </form>
  </div>
</template>

<script setup>
import { ref, computed, onMounted, inject } from 'vue'
import { useRoute, useRouter } from 'vue-router'

const route = useRoute()
const router = useRouter()
const isAdmin = inject('isAdmin')
isAdmin.value = true

const isEdit = computed(() => !!route.params.id)

const form = ref({
  title: '',
  slug: '',
  content: '',
  bannerFile: null,
  bannerPreview: null,
  existingBanner: null
})

const galleryImages = ref([]) // New images
const existingGallery = ref([]) // Existing images from DB
const saving = ref(false)
const isDragOver = ref(false)
const isGalleryDragOver = ref(false)

const API_URL = 'http://localhost:8000/api'

const allGalleryImages = computed(() => {
  const existing = existingGallery.value.map(img => ({
    key: `existing-${img.id}`,
    src: `/articles/${img.image_path}`,
    isExisting: true,
    id: img.id
  }))
  
  const newImages = galleryImages.value.map((img, index) => ({
    key: `new-${index}`,
    src: img.preview,
    isExisting: false,
    file: img.file
  }))
  
  return [...existing, ...newImages]
})

let galleryDragIndex = null

onMounted(async () => {
  if (isEdit.value) {
    await loadArticle()
  }
})

async function loadArticle() {
  try {
    const response = await fetch(`${API_URL}/articles/${route.params.id}`)
    if (!response.ok) {
      // Try by ID endpoint might not exist, we need to get all and find
      const allResponse = await fetch(`${API_URL}/articles`)
      const allData = await allResponse.json()
      const article = allData.articles.find(a => a.id === parseInt(route.params.id))
      if (article) {
        form.value.title = article.title
        form.value.slug = article.slug
        form.value.content = article.content
        form.value.existingBanner = article.banner_image
        existingGallery.value = article.gallery || []
      }
    } else {
      const data = await response.json()
      const article = data.article
      form.value.title = article.title
      form.value.slug = article.slug
      form.value.content = article.content
      form.value.existingBanner = article.banner_image
      existingGallery.value = article.gallery || []
    }
  } catch (error) {
    console.error('Error loading article:', error)
  }
}

function handleBannerSelect(event) {
  const file = event.target.files[0]
  if (file) {
    form.value.bannerFile = file
    form.value.bannerPreview = URL.createObjectURL(file)
  }
}

function handleBannerDrop(event) {
  isDragOver.value = false
  const file = event.dataTransfer.files[0]
  if (file && file.type.startsWith('image/')) {
    form.value.bannerFile = file
    form.value.bannerPreview = URL.createObjectURL(file)
  }
}

function removeBanner() {
  form.value.bannerFile = null
  form.value.bannerPreview = null
  form.value.existingBanner = null
}

function handleGallerySelect(event) {
  const files = Array.from(event.target.files)
  addGalleryFiles(files)
}

function handleGalleryDrop(event) {
  isGalleryDragOver.value = false
  const files = Array.from(event.dataTransfer.files)
  addGalleryFiles(files)
}

function addGalleryFiles(files) {
  files.forEach(file => {
    if (file.type.startsWith('image/')) {
      galleryImages.value.push({
        file,
        preview: URL.createObjectURL(file)
      })
    }
  })
}

function removeGalleryImage(index, isExisting) {
  if (isExisting) {
    existingGallery.value.splice(index, 1)
  } else {
    galleryImages.value.splice(index, 1)
  }
}

function onGalleryDragStart(event, index) {
  galleryDragIndex = index
  event.dataTransfer.effectAllowed = 'move'
}

function onGalleryDragOver(event) {
  event.preventDefault()
  event.dataTransfer.dropEffect = 'move'
}

function onGalleryDrop(event, targetIndex) {
  event.preventDefault()
  if (galleryDragIndex === null || galleryDragIndex === targetIndex) return

  const allImages = allGalleryImages.value
  const draggedItem = allImages[galleryDragIndex]
  
  // Remove from old position
  allImages.splice(galleryDragIndex, 1)
  // Insert at new position
  allImages.splice(targetIndex, 0, draggedItem)

  // Now we need to update existingGallery and galleryImages based on the new order
  const newExisting = []
  const newGallery = []
  
  allImages.forEach(img => {
    if (img.isExisting) {
      newExisting.push(existingGallery.value.find(e => e.id === img.id))
    } else {
      const originalIndex = img.key.split('-')[1]
      newGallery.push(galleryImages.value[parseInt(originalIndex)])
    }
  })

  existingGallery.value = newExisting.filter(Boolean)
  galleryImages.value = newGallery

  galleryDragIndex = null
}

async function saveArticle() {
  saving.value = true

  try {
    const formData = new FormData()
    formData.append('title', form.value.title)
    formData.append('slug', form.value.slug)
    formData.append('content', form.value.content)
    
    if (form.value.bannerFile) {
      formData.append('banner_image', form.value.bannerFile)
    }

    let url = `${API_URL}/admin/articles`
    let method = 'POST'

    if (isEdit.value) {
      url = `${API_URL}/admin/articles/${route.params.id}`
      method = 'PUT'
    }

    const response = await fetch(url, {
      method,
      body: formData
    })

    if (!response.ok) {
      throw new Error('Failed to save article')
    }

    const data = await response.json()
    const articleId = data.article_id || route.params.id

    // Upload gallery images if any
    if (galleryImages.value.length > 0) {
      const galleryFormData = new FormData()
      galleryImages.value.forEach(img => {
        galleryFormData.append('images', img.file)
      })

      const galleryResponse = await fetch(`${API_URL}/admin/articles/${articleId}/gallery`, {
        method: 'POST',
        body: galleryFormData
      })

      if (!galleryResponse.ok) {
        console.error('Failed to upload gallery images')
      }
    }

    // Delete removed gallery images
    const currentExistingIds = existingGallery.value.map(img => img.id)
    // We would need to track which existing images were removed
    
    alert('Article saved successfully!')
    router.push('/admin')
  } catch (error) {
    console.error('Error saving article:', error)
    alert('Error saving article: ' + error.message)
  } finally {
    saving.value = false
  }
}
</script>

<style scoped>
.article-editor h1 {
  margin-bottom: 2rem;
  color: #2c3e50;
}

.form-actions {
  display: flex;
  gap: 1rem;
}

.gallery-preview {
  margin-top: 1rem;
}

.gallery-preview-item {
  cursor: move;
}
</style>
