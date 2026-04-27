<template>
  <div id="app">
    <header v-if="!isAdmin">
      <div class="container">
        <h1>Blog</h1>
        <nav>
          <router-link to="/">Home</router-link>
          <router-link to="/admin">Admin</router-link>
        </nav>
      </div>
    </header>
    
    <div class="admin-nav" v-else>
      <div class="container">
        <router-link to="/admin">Articles</router-link>
        <router-link to="/admin/article/new">New Article</router-link>
        <router-link to="/">View Site</router-link>
      </div>
    </div>

    <main class="container">
      <router-view />
    </main>
  </div>
</template>

<script setup>
import { ref, provide } from 'vue'

const isAdmin = ref(false)

provide('isAdmin', isAdmin)
</script>
