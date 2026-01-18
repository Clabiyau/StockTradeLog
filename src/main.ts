import { createApp } from 'vue'
import App from './App.vue'
import moment from 'moment'
import 'moment/locale/zh-cn'
import './index.css'

// 全局设置 moment 为中文（确保 vis-timeline 使用中文）
moment.locale('zh-cn')

createApp(App).mount('#app')
