import { StrictMode } from "react"
import "./index.css"
import { createRoot } from "react-dom/client"
import { BrowserRouter } from "react-router-dom"
import { App } from "./App"
import { NotificationProvider } from "./context/NotificationContext"
import { I18nProvider } from "./i18n"

const container = document.getElementById("root")
if (!container) {
  throw new Error("Root element not found")
}
const root = createRoot(container)
root.render(
  <StrictMode>
    <BrowserRouter>
      <I18nProvider>
        <NotificationProvider>
          <App />
        </NotificationProvider>
      </I18nProvider>
    </BrowserRouter>
  </StrictMode>,
)
