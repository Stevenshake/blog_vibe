<template>
  <div class="home">
    <h1>All Articles</h1>
    <div class="article-list" v-if="articles.length > 0">
      <div 
        v-for="article in articles" 
        :key="article.id" 
        class="article-card"
        @click="goToArticle(article.slug)"
      >
        <img 
          v-if="article.banner_image" 
          :src="`/articles/${article.banner_image}`" 
          :alt="article.title"
          class="article-card-image"
        />
        <div v-else class="article-card-image" style="background: #ddd; display: flex; align-items: center; justify-content: center; color: #666;">
          No Image
        </div>
        <div class="article-card-content">
          <h2 class="article-card-title">{{ article.title }}</h2>
          <p class="article-card-excerpt">{{ getExcerpt(article.content) }}</p>
          <span class="article-card-link">Read more →</span>
        </div>
      </div>
    </div>
    <div v-else class="no-articles">
      <p>No articles yet.</p>
    </div>
  </div>
</template>

<script setup>
import { ref, onMounted } from 'vue'
import { useRouter } from 'vue-router'

const router = useRouter()
const articles = ref([])

const API_URL = 'http://localhost:8000/api'

onMounted(async () => {
  await fetchArticles()
})

async function fetchArticles() {
  try {
    const response = await fetch(`${API_URL}/articles`)
    const data = await response.json()
    articles.value = data.articles || []
  } catch (error) {
    console.error('Error fetching articles:', error)
  }
}

function getExcerpt(content) {
  // Strip markdown and get first 2 lines
  const plainText = content.replace(/[#*`\[\]\(\)]/g, '').replace(/\n+/g, ' ')
  const words = plainText.split(' ')
  return words.slice(0, 50).join(' ') + (words.length > 50 ? '...' : '')
}

function goToArticle(slug) {
  router.push(`/article/${slug}`)
}
</script>

<style scoped>
.home h1 {
  margin-bottom: 2rem;
  color: #2c3e50;
}

.no-articles {
  text-align: center;
  padding: 4rem;
  background: white;
  border-radius: 8px;
  box-shadow: 0 2px 4px rgba(0, 0, 0, 0.1);
}

.article-card {
  cursor: pointer;
}
</style>
