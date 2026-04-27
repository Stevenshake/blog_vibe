import { createRouter, createWebHistory } from 'vue-router'
import Home from './views/Home.vue'
import Article from './views/Article.vue'
import Admin from './views/Admin.vue'
import ArticleEditor from './views/ArticleEditor.vue'

const routes = [
  {
    path: '/',
    name: 'Home',
    component: Home
  },
  {
    path: '/article/:slug',
    name: 'Article',
    component: Article
  },
  {
    path: '/admin',
    name: 'Admin',
    component: Admin
  },
  {
    path: '/admin/article/new',
    name: 'NewArticle',
    component: ArticleEditor
  },
  {
    path: '/admin/article/:id',
    name: 'EditArticle',
    component: ArticleEditor
  }
]

const router = createRouter({
  history: createWebHistory(),
  routes
})

export default router
