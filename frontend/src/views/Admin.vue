<template>
  <div class="admin">
    <h1>Manage Articles</h1>
    
    <div class="admin-actions" style="margin-bottom: 2rem;">
      <button @click="toggleReorderMode" class="btn" :class="reorderMode ? 'btn-secondary' : 'btn-primary'">
        {{ reorderMode ? 'Cancel Reordering' : 'Reorder Articles' }}
      </button>
      <button v-if="reorderMode" @click="saveReorder" class="btn btn-success">
        Save Order
      </button>
    </div>

    <div class="admin-table">
      <table>
        <thead>
          <tr>
            <th>Title</th>
            <th>Slug</th>
            <th>Created</th>
            <th>Actions</th>
          </tr>
        </thead>
        <tbody>
          <tr 
            v-for="article in articles" 
            :key="article.id"
            :class="{ 'dragging': draggingId === article.id }"
            :draggable="reorderMode"
            @dragstart="onDragStart($event, article.id)"
            @dragover="onDragOver($event)"
            @drop="onDrop($event, article.id)"
          >
            <td>{{ article.title }}</td>
            <td>{{ article.slug }}</td>
            <td>{{ formatDate(article.created_at) }}</td>
            <td>
              <router-link :to="`/admin/article/${article.id}`" class="btn btn-primary" style="margin-right: 0.5rem;">
                Edit
              </router-link>
              <button @click="deleteArticle(article.id)" class="btn btn-danger">
                Delete
              </button>
            </td>
          </tr>
        </tbody>
      </table>
    </div>

    <div v-if="articles.length === 0" style="text-align: center; padding: 4rem;">
      <p>No articles yet.</p>
      <router-link to="/admin/article/new" class="btn btn-primary" style="margin-top: 1rem;">
        Create First Article
      </router-link>
    </div>
  </div>
</template>

<script setup>
import { ref, onMounted, inject } from 'vue'
import { useRouter } from 'vue-router'

const router = useRouter()
const isAdmin = inject('isAdmin')
isAdmin.value = true

const articles = ref([])
const reorderMode = ref(false)
const draggingId = ref(null)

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

function toggleReorderMode() {
  reorderMode.value = !reorderMode.value
  if (!reorderMode.value) {
    draggingId.value = null
  }
}

function onDragStart(event, id) {
  draggingId.value = id
  event.dataTransfer.effectAllowed = 'move'
}

function onDragOver(event) {
  event.preventDefault()
  event.dataTransfer.dropEffect = 'move'
}

function onDrop(event, targetId) {
  event.preventDefault()
  if (draggingId.value === targetId) return

  const draggedIndex = articles.value.findIndex(a => a.id === draggingId.value)
  const targetIndex = articles.value.findIndex(a => a.id === targetId)

  const draggedItem = articles.value[draggedIndex]
  articles.value.splice(draggedIndex, 1)
  articles.value.splice(targetIndex, 0, draggedItem)

  draggingId.value = null
}

async function saveReorder() {
  try {
    const articleIds = articles.value.map(a => a.id).join(',')
    const formData = new FormData()
    formData.append('article_ids', articleIds)

    const response = await fetch(`${API_URL}/admin/articles/reorder`, {
      method: 'PUT',
      body: formData
    })

    if (response.ok) {
      reorderMode.value = false
      alert('Order saved successfully!')
    } else {
      alert('Failed to save order')
    }
  } catch (error) {
    console.error('Error saving order:', error)
    alert('Error saving order')
  }
}

async function deleteArticle(id) {
  if (!confirm('Are you sure you want to delete this article?')) return

  try {
    const response = await fetch(`${API_URL}/admin/articles/${id}`, {
      method: 'DELETE'
    })

    if (response.ok) {
      articles.value = articles.value.filter(a => a.id !== id)
      alert('Article deleted successfully!')
    } else {
      alert('Failed to delete article')
    }
  } catch (error) {
    console.error('Error deleting article:', error)
    alert('Error deleting article')
  }
}

function formatDate(dateString) {
  return new Date(dateString).toLocaleDateString()
}
</script>

<style scoped>
.admin h1 {
  margin-bottom: 2rem;
  color: #2c3e50;
}

.admin-actions {
  display: flex;
  gap: 1rem;
}

.dragging {
  opacity: 0.5;
  background: #f0f0f0;
}

tbody tr[draggable="true"] {
  cursor: move;
}
</style>
