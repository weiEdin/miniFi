import { StrictMode } from 'react'
import { createRoot } from 'react-dom/client'
import './i18n'
import './index.css'
import App from './App.tsx'

const savedLanguage = localStorage.getItem('preferred_language')
if (savedLanguage) {
  import('i18next').then(({ default: i18n }) => {
    i18n.changeLanguage(savedLanguage)
  })
}

createRoot(document.getElementById('root')!).render(
  <StrictMode>
    <App />
  </StrictMode>,
)
