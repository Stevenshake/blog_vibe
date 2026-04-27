<template>
  <div class="article-detail" v-if="article">
    <img 
      v-if="article.banner_image" 
      :src="`/articles/${article.banner_image}`" 
      :alt="article.title"
      class="article-banner"
    />
    <div class="article-content">
      <h1>{{ article.title }}</h1>
      <div class="article-body" v-html="renderedContent"></div>
      
      <!-- Gallery -->
      <div class="gallery" v-if="article.gallery && article.gallery.length > 0">
        <h3>Gallery</h3>
        <div class="gallery-grid">
          <div 
            v-for="image in article.gallery" 
            :key="image.id"
            class="gallery-item"
            @click="openLightbox(image.image_path)"
          >
            <img :src="`/articles/${image.image_path}`" :alt="'Gallery image ' + image.id" />
          </div>
        </div>
      </div>
    </div>

    <!-- Lightbox -->
    <div class="lightbox" v-if="lightboxImage" @click="closeLightbox">
      <span class="close-lightbox">&times;</span>
      <img :src="`/articles/${lightboxImage}`" alt="Full size" />
    </div>
  </div>

  <div class="loading" v-else>
    <p>Loading...</p>
  </div>
</template>

<script setup>
import { ref, onMounted, computed } from 'vue'
import { useRoute } from 'vue-router'
import { marked } from 'marked'

const route = useRoute()
const article = ref(null)
const lightboxImage = ref(null)

const API_URL = 'http://localhost:8000/api'

const renderedContent = computed(() => {
  if (!article.value) return ''
  return marked.parse(article.value.content || '')
})

onMounted(async () => {
  await fetchArticle()
})

async function fetchArticle() {
  try {
    const response = await fetch(`${API_URL}/articles/${route.params.slug}`)
    const data = await response.json()
    article.value = data.article
  } catch (error) {
    console.error('Error fetching article:', error)
  }
}

function openLightbox(imagePath) {
  lightboxImage.value = imagePath
}

function closeLightbox() {
  lightboxImage.value = null
}
</script>

<style scoped>
.loading {
  text-align: center;
  padding: 4rem;
}

.lightbox {
  position: fixed;
  top: 0;
  left: 0;
  width: 100%;
  height: 100%;
  background: rgba(0, 0, 0, 0.9);
  display: flex;
  align-items: center;
  justify-content: center;
  z-index: 1000;
  cursor: pointer;
}

.lightbox img {
  max-width: 90%;
  max-height: 90%;
  object-fit: contain;
}

.close-lightbox {
  position: absolute;
  top: 20px;
  right: 30px;
  color: white;
  font-size: 40px;
  font-weight: bold;
}
</style>
