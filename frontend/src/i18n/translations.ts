export type Language = "ru" | "en" | "es"

export const LANGUAGES: Language[] = ["ru", "en", "es"]

export const LANGUAGE_NAMES: Record<Language, string> = {
  ru: "RU",
  en: "EN",
  es: "ES",
}

export interface Translations {
  // Navigation
  nav: {
    generator: string
    gallery: string
    settings: string
  }
  // Gallery page
  gallery: {
    title: string
    description: string
    emptyDescription: string
    loading: string
    errorTitle: string
    emptyState: string
    createFirst: string
  }
  // Generator page
  generator: {
    title: string
    description: string
    promptLabel: string
    promptPlaceholder: string
    styleLabel: string
    customStyleName: string
    customStyleEnergy: string
    languageLabel: string
    variantsLabel: string
    generateButton: string
    generating: string
    successTitle: string
    successDescription: string
    errorTitle: string
    // Hero section
    heroTitle1: string
    heroTitle2: string
    heroTitle3: string
    heroDescription: string
    // Form fields
    formTitle: string
    formSubtitle: string
    required: string
    optional: string
    minCharsHint: string
    descriptionLabel: string
    descriptionPlaceholder: string
    teaserPlaceholder: string
    textLabel: string
    textPlaceholder: string
    // Variants
    variant1: string
    variant3: string
    variant5: string
    variantSingle: string
    variantPlural: string
    generatingBanners: string
    generatingHint: string
    // Reference image
    referenceImageLabel: string
    referenceImageHint: string
    referenceImageFormats: string
    removeImage: string
    // Success
    viewInGallery: string
    // Onboarding
    onboardingTitle: string
    onboardingStep1Title: string
    onboardingStep1Desc: string
    onboardingStep2Title: string
    onboardingStep2Desc: string
    onboardingStep3Title: string
    onboardingStep3Desc: string
    onboardingHint: string
  }
  // Banner card
  bannerCard: {
    edit: string
    download: string
    delete: string
    deleteConfirm: string
    deleteSuccess: string
    prompt: string
  }
  // Results grid
  results: {
    title: string
    banner: string
    banners24: string
    banners5plus: string
    downloadAll: string
    downloading: string
    clear: string
  }
  // Editor
  editor: {
    title: string
    back: string
    undo: string
    redo: string
    layers: string
    typography: string
    style: string
    prompt: string
    download: string
    exporting: string
    loadingBanner: string
    bannerNotFound: string
    bannerIdMissing: string
    loadError: string
    newText: string
    // Typography panel
    text: string
    font: string
    weight: string
    size: string
    spacing: string
    lineHeight: string
    alignLeft: string
    alignCenter: string
    alignRight: string
    textBackground: string
    enableBackground: string
    backgroundColor: string
    opacity: string
    padding: string
    borderRadius: string
    // AI Edit
    aiEdit: string
    aiEditPrompt: string
    aiEditPlaceholder: string
    aiEditButton: string
    aiEditing: string
    aiEditSuccess: string
    aiEditError: string
    // Model selection
    selectModel: string
    modelKlein: string
    modelKleinDesc: string
    modelQwenEdit: string
    modelQwenEditDesc: string
  }
  // Settings
  settings: {
    title: string
    description: string
    profilesTitle: string
    loading: string
    error: string
    name: string
    energy: string
    artDirection: string
    camera: string
    lighting: string
    grade: string
    texture: string
    composition: string
    graphics: string
    save: string
    saving: string
    saved: string
    reset: string
    default: string
    basicSection: string
    visualSection: string
    styleSection: string
    unsavedChanges: string
    editingProfile: string
    selectProfile: string
    selectProfileHint: string
    createCustom: string
    customProfile: string
    customKey: string
    customKeyHint: string
    deleteProfile: string
    deleteConfirm: string
    custom: string
  }
  // Styles
  styles: {
    minimalist: string
    bold: string
    elegant: string
    modern: string
    vibrant: string
    corporate: string
    promo: string
    retro: string
    tech: string
    flat: string
  }
  // Common
  common: {
    loading: string
    error: string
    save: string
    cancel: string
    delete: string
    close: string
    backToGallery: string
    retry: string
  }
  // Version History
  versionHistory: {
    title: string
    loading: string
    noVersions: string
    original: string
    current: string
    versionsCount: string
    deleteVersion: string
    deleteVersionConfirm: string
    cannotDeleteCurrent: string
  }
  // Notifications
  notifications: {
    title: string
    bell: string
    empty: string
    markAllRead: string
    clearAll: string
    justNow: string
  }
}

export const translations: Record<Language, Translations> = {
  ru: {
    nav: {
      generator: "Генератор",
      gallery: "Галерея",
      settings: "Настройки",
    },
    gallery: {
      title: "ГАЛЕРЕЯ",
      description: "Ваши сгенерированные баннеры.",
      emptyDescription: "Пока у вас нет баннеров. Сгенерируйте их в генераторе.",
      loading: "Загрузка баннеров...",
      errorTitle: "Ошибка загрузки",
      emptyState: "Баннеры появятся здесь после генерации.",
      createFirst: "Создать первый баннер",
    },
    generator: {
      title: "ГЕНЕРАТОР",
      description: "Создайте уникальные баннеры с помощью ИИ",
      promptLabel: "Промпт",
      promptPlaceholder: "Опишите желаемый баннер...",
      styleLabel: "Стиль",
      customStyleName: "Свой промпт",
      customStyleEnergy: "полный контроль над генерацией",
      languageLabel: "Язык текста",
      variantsLabel: "Количество вариантов",
      generateButton: "Сгенерировать",
      generating: "Генерация...",
      successTitle: "Генерация завершена",
      successDescription: "Баннеры сохранены в галерее.",
      errorTitle: "Ошибка генерации",
      heroTitle1: "СОЗДАВАЙТЕ",
      heroTitle2: "БАННЕРЫ",
      heroTitle3: "ЗА СЕКУНДЫ",
      heroDescription:
        "Опишите идею — получите готовые баннеры высокого разрешения для ваших маркетинговых кампаний. Искусственный интеллект сделает всю работу за вас.",
      formTitle: "Генератор баннеров",
      formSubtitle: "Опишите идею — ИИ создаст баннер",
      required: "обязательно",
      optional: "опционально",
      minCharsHint: "Минимум 10 символов",
      descriptionLabel: "Описание баннера",
      descriptionPlaceholder: "Опишите ваш баннер...",
      teaserPlaceholder: "пиши тут",
      textLabel: "Текст на баннере",
      textPlaceholder: "Введите текст для размещения на баннере...",
      variant1: "1 вариант",
      variant3: "3 варианта",
      variant5: "5 вариантов",
      variantSingle: "вариант",
      variantPlural: "вариантов",
      generatingBanners: "Генерируем баннеры...",
      generatingHint: "Это может занять несколько секунд",
      referenceImageLabel: "Референс изображение",
      referenceImageHint: "Загрузите изображение для использования как референс стиля",
      referenceImageFormats: "PNG, JPG, WebP до 10 МБ",
      removeImage: "Удалить",
      viewInGallery: "Открыть в галерее",
      // Onboarding
      onboardingTitle: "Как это работает",
      onboardingStep1Title: "Опишите идею",
      onboardingStep1Desc: "Напишите что хотите увидеть на баннере",
      onboardingStep2Title: "Добавьте референс",
      onboardingStep2Desc: "Загрузите изображение для вдохновения",
      onboardingStep3Title: "Генерируйте",
      onboardingStep3Desc: "AI создаст уникальные варианты",
      onboardingHint: "Заполните форму и нажмите кнопку",
    },
    bannerCard: {
      edit: "Редактировать",
      download: "Скачать",
      delete: "Удалить",
      deleteConfirm: "Удалить баннер и все его версии?",
      deleteSuccess: "Баннер удалён",
      prompt: "Промпт",
    },
    results: {
      title: "Результаты",
      banner: "баннер",
      banners24: "баннера",
      banners5plus: "баннеров",
      downloadAll: "Скачать все",
      downloading: "Скачивание...",
      clear: "Очистить",
    },
    editor: {
      title: "Редактирование баннера",
      back: "Галерея",
      undo: "Отменить",
      redo: "Вернуть",
      layers: "Слои",
      typography: "Текст",
      style: "Стиль",
      prompt: "Промпт",
      download: "Скачать",
      exporting: "Экспорт...",
      loadingBanner: "Загрузка баннера...",
      bannerNotFound: "Баннер не найден",
      bannerIdMissing: "ID баннера не указан",
      loadError: "Ошибка загрузки баннера",
      newText: "Новый текст",
      text: "Текст",
      font: "Шрифт",
      weight: "Начертание",
      size: "Размер",
      spacing: "Интервал",
      lineHeight: "Высота строки",
      alignLeft: "По левому краю",
      alignCenter: "По центру",
      alignRight: "По правому краю",
      textBackground: "Фон текста",
      enableBackground: "Включить подложку",
      backgroundColor: "Цвет подложки",
      opacity: "Прозрачность",
      padding: "Отступ",
      borderRadius: "Скругление",
      aiEdit: "AI Редактор",
      aiEditPrompt: "Опишите изменения",
      aiEditPlaceholder: "Измените цвет фона на синий, добавьте закат...",
      aiEditButton: "Применить AI",
      aiEditing: "AI редактирует...",
      aiEditSuccess: "Изображение отредактировано",
      aiEditError: "Ошибка AI редактирования",
      selectModel: "Выберите модель",
      modelKlein: "FLUX.2 Klein",
      modelKleinDesc: "Быстрая перегенерация с референсом",
      modelQwenEdit: "Qwen Edit",
      modelQwenEditDesc: "Точное редактирование деталей",
    },
    settings: {
      title: "НАСТРОЙКИ",
      description: "Настройте профили стилей генерации баннеров",
      profilesTitle: "Профили стилей",
      loading: "Загрузка профилей...",
      error: "Ошибка загрузки профилей",
      name: "Название",
      energy: "Энергия",
      artDirection: "Арт-направление",
      camera: "Камера",
      lighting: "Освещение",
      grade: "Грейдинг",
      texture: "Текстура",
      composition: "Композиция",
      graphics: "Графика",
      save: "Сохранить",
      saving: "Сохранение...",
      saved: "Сохранено",
      reset: "Сбросить",
      default: "По умолчанию",
      basicSection: "Основные",
      visualSection: "Визуальные эффекты",
      styleSection: "Стиль и обработка",
      unsavedChanges: "Есть несохранённые изменения",
      editingProfile: "Редактирование профиля",
      selectProfile: "Выберите профиль",
      selectProfileHint: "Кликните на профиль слева для редактирования",
      createCustom: "Создать свой стиль",
      customProfile: "Пользовательский стиль",
      customKey: "Ключ стиля",
      customKeyHint: "Уникальный идентификатор (латиница, без пробелов)",
      deleteProfile: "Удалить",
      deleteConfirm: "Удалить этот пользовательский стиль?",
      custom: "Пользовательский",
    },
    styles: {
      minimalist: "Минималистичный",
      bold: "Смелый",
      elegant: "Элегантный",
      modern: "Современный",
      vibrant: "Яркий",
      corporate: "Корпоративный",
      promo: "Промо",
      retro: "Ретро",
      tech: "Технологичный",
      flat: "Плоский",
    },
    common: {
      loading: "Загрузка...",
      error: "Ошибка",
      save: "Сохранить",
      cancel: "Отмена",
      delete: "Удалить",
      close: "Закрыть",
      backToGallery: "Вернуться в галерею",
      retry: "Повторить",
    },
    versionHistory: {
      title: "История",
      loading: "Загрузка истории...",
      noVersions: "Нет истории версий",
      original: "Оригинал",
      current: "Текущая",
      versionsCount: "{count} версий",
      deleteVersion: "Удалить версию",
      deleteVersionConfirm: "Удалить эту версию?",
      cannotDeleteCurrent: "Нельзя удалить текущую версию",
    },
    notifications: {
      title: "Уведомления",
      bell: "Уведомления",
      empty: "Нет уведомлений",
      markAllRead: "Прочитать все",
      clearAll: "Очистить все",
      justNow: "сейчас",
    },
  },
  en: {
    nav: {
      generator: "Generator",
      gallery: "Gallery",
      settings: "Settings",
    },
    gallery: {
      title: "GALLERY",
      description: "Your generated banners.",
      emptyDescription: "No banners yet. Generate them in the generator.",
      loading: "Loading banners...",
      errorTitle: "Load error",
      emptyState: "Banners will appear here after generation.",
      createFirst: "Create first banner",
    },
    generator: {
      title: "GENERATOR",
      description: "Create unique banners with AI",
      promptLabel: "Prompt",
      promptPlaceholder: "Describe the desired banner...",
      styleLabel: "Style",
      customStyleName: "Custom prompt",
      customStyleEnergy: "full control over generation",
      languageLabel: "Text language",
      variantsLabel: "Number of variants",
      generateButton: "Generate",
      generating: "Generating...",
      successTitle: "Generation complete",
      successDescription: "Banners saved to gallery.",
      errorTitle: "Generation error",
      heroTitle1: "CREATE",
      heroTitle2: "BANNERS",
      heroTitle3: "IN SECONDS",
      heroDescription:
        "Describe your idea — get ready-made high resolution banners for your marketing campaigns. AI will do all the work for you.",
      formTitle: "Banner Generator",
      formSubtitle: "Describe your idea — AI will create the banner",
      required: "required",
      optional: "optional",
      minCharsHint: "Minimum 10 characters",
      descriptionLabel: "Banner description",
      descriptionPlaceholder: "Describe your banner...",
      teaserPlaceholder: "type here",
      textLabel: "Text on banner",
      textPlaceholder: "Enter text to place on the banner...",
      variant1: "1 variant",
      variant3: "3 variants",
      variant5: "5 variants",
      variantSingle: "variant",
      variantPlural: "variants",
      generatingBanners: "Generating banners...",
      generatingHint: "This may take a few seconds",
      referenceImageLabel: "Reference image",
      referenceImageHint: "Upload an image to use as style reference",
      referenceImageFormats: "PNG, JPG, WebP up to 10 MB",
      removeImage: "Remove",
      viewInGallery: "View in gallery",
      // Onboarding
      onboardingTitle: "How it works",
      onboardingStep1Title: "Describe your idea",
      onboardingStep1Desc: "Write what you want to see on the banner",
      onboardingStep2Title: "Add a reference",
      onboardingStep2Desc: "Upload an image for inspiration",
      onboardingStep3Title: "Generate",
      onboardingStep3Desc: "AI will create unique variants",
      onboardingHint: "Fill the form and click the button",
    },
    bannerCard: {
      edit: "Edit",
      download: "Download",
      delete: "Delete",
      deleteConfirm: "Delete banner and all its versions?",
      deleteSuccess: "Banner deleted",
      prompt: "Prompt",
    },
    results: {
      title: "Results",
      banner: "banner",
      banners24: "banners",
      banners5plus: "banners",
      downloadAll: "Download all",
      downloading: "Downloading...",
      clear: "Clear",
    },
    editor: {
      title: "Edit banner",
      back: "Gallery",
      undo: "Undo",
      redo: "Redo",
      layers: "Layers",
      typography: "Text",
      style: "Style",
      prompt: "Prompt",
      download: "Download",
      exporting: "Exporting...",
      loadingBanner: "Loading banner...",
      bannerNotFound: "Banner not found",
      bannerIdMissing: "Banner ID is missing",
      loadError: "Failed to load banner",
      newText: "New text",
      text: "Text",
      font: "Font",
      weight: "Weight",
      size: "Size",
      spacing: "Spacing",
      lineHeight: "Line height",
      alignLeft: "Align left",
      alignCenter: "Align center",
      alignRight: "Align right",
      textBackground: "Text background",
      enableBackground: "Enable background",
      backgroundColor: "Background color",
      opacity: "Opacity",
      padding: "Padding",
      borderRadius: "Border radius",
      aiEdit: "AI Editor",
      aiEditPrompt: "Describe changes",
      aiEditPlaceholder: "Change background to blue, add sunset...",
      aiEditButton: "Apply AI",
      aiEditing: "AI editing...",
      aiEditSuccess: "Image edited",
      aiEditError: "AI edit error",
      selectModel: "Select model",
      modelKlein: "FLUX.2 Klein",
      modelKleinDesc: "Fast regeneration with reference",
      modelQwenEdit: "Qwen Edit",
      modelQwenEditDesc: "Precise detail editing",
    },
    settings: {
      title: "SETTINGS",
      description: "Configure banner generation style profiles",
      profilesTitle: "Style profiles",
      loading: "Loading profiles...",
      error: "Failed to load profiles",
      name: "Name",
      energy: "Energy",
      artDirection: "Art direction",
      camera: "Camera",
      lighting: "Lighting",
      grade: "Grade",
      texture: "Texture",
      composition: "Composition",
      graphics: "Graphics",
      save: "Save",
      saving: "Saving...",
      saved: "Saved",
      reset: "Reset",
      default: "Default",
      basicSection: "Basic",
      visualSection: "Visual effects",
      styleSection: "Style & processing",
      unsavedChanges: "Unsaved changes",
      editingProfile: "Editing profile",
      selectProfile: "Select a profile",
      selectProfileHint: "Click on a profile on the left to edit",
      createCustom: "Create custom style",
      customProfile: "Custom style",
      customKey: "Style key",
      customKeyHint: "Unique identifier (latin letters, no spaces)",
      deleteProfile: "Delete",
      deleteConfirm: "Delete this custom style?",
      custom: "Custom",
    },
    styles: {
      minimalist: "Minimalist",
      bold: "Bold",
      elegant: "Elegant",
      modern: "Modern",
      vibrant: "Vibrant",
      corporate: "Corporate",
      promo: "Promo",
      retro: "Retro",
      tech: "Tech",
      flat: "Flat",
    },
    common: {
      loading: "Loading...",
      error: "Error",
      save: "Save",
      cancel: "Cancel",
      delete: "Delete",
      close: "Close",
      backToGallery: "Back to gallery",
      retry: "Retry",
    },
    versionHistory: {
      title: "History",
      loading: "Loading history...",
      noVersions: "No version history",
      original: "Original",
      current: "Current",
      versionsCount: "{count} versions",
      deleteVersion: "Delete version",
      deleteVersionConfirm: "Delete this version?",
      cannotDeleteCurrent: "Cannot delete current version",
    },
    notifications: {
      title: "Notifications",
      bell: "Notifications",
      empty: "No notifications",
      markAllRead: "Mark all as read",
      clearAll: "Clear all",
      justNow: "now",
    },
  },
  es: {
    nav: {
      generator: "Generador",
      gallery: "Galeria",
      settings: "Ajustes",
    },
    gallery: {
      title: "GALERIA",
      description: "Tus banners generados.",
      emptyDescription: "Aun no tienes banners. Genera en el generador.",
      loading: "Cargando banners...",
      errorTitle: "Error de carga",
      emptyState: "Los banners apareceran aqui despues de la generacion.",
      createFirst: "Crear primer banner",
    },
    generator: {
      title: "GENERADOR",
      description: "Crea banners unicos con IA",
      promptLabel: "Prompt",
      promptPlaceholder: "Describe el banner deseado...",
      styleLabel: "Estilo",
      customStyleName: "Prompt personalizado",
      customStyleEnergy: "control total sobre la generación",
      languageLabel: "Idioma del texto",
      variantsLabel: "Numero de variantes",
      generateButton: "Generar",
      generating: "Generando...",
      successTitle: "Generacion completada",
      successDescription: "Banners guardados en la galeria.",
      errorTitle: "Error de generacion",
      heroTitle1: "CREA",
      heroTitle2: "BANNERS",
      heroTitle3: "EN SEGUNDOS",
      heroDescription:
        "Describe tu idea — obtén banners de alta resolución listos para tus campañas de marketing. La IA hará todo el trabajo por ti.",
      formTitle: "Generador de banners",
      formSubtitle: "Describe tu idea — la IA creará el banner",
      required: "obligatorio",
      optional: "opcional",
      minCharsHint: "Mínimo 10 caracteres",
      descriptionLabel: "Descripcion del banner",
      descriptionPlaceholder: "Describe tu banner...",
      teaserPlaceholder: "escribe aquí",
      textLabel: "Texto en el banner",
      textPlaceholder: "Introduce el texto para colocar en el banner...",
      variant1: "1 variante",
      variant3: "3 variantes",
      variant5: "5 variantes",
      variantSingle: "variante",
      variantPlural: "variantes",
      generatingBanners: "Generando banners...",
      generatingHint: "Esto puede tardar unos segundos",
      referenceImageLabel: "Imagen de referencia",
      referenceImageHint: "Sube una imagen para usarla como referencia de estilo",
      referenceImageFormats: "PNG, JPG, WebP hasta 10 MB",
      removeImage: "Eliminar",
      viewInGallery: "Ver en galeria",
      // Onboarding
      onboardingTitle: "Como funciona",
      onboardingStep1Title: "Describe tu idea",
      onboardingStep1Desc: "Escribe lo que quieres ver en el banner",
      onboardingStep2Title: "Agrega una referencia",
      onboardingStep2Desc: "Sube una imagen para inspiracion",
      onboardingStep3Title: "Genera",
      onboardingStep3Desc: "AI creara variantes unicas",
      onboardingHint: "Completa el formulario y haz clic",
    },
    bannerCard: {
      edit: "Editar",
      download: "Descargar",
      delete: "Eliminar",
      deleteConfirm: "¿Eliminar banner y todas sus versiones?",
      deleteSuccess: "Banner eliminado",
      prompt: "Prompt",
    },
    results: {
      title: "Resultados",
      banner: "banner",
      banners24: "banners",
      banners5plus: "banners",
      downloadAll: "Descargar todo",
      downloading: "Descargando...",
      clear: "Limpiar",
    },
    editor: {
      title: "Editar banner",
      back: "Galeria",
      undo: "Deshacer",
      redo: "Rehacer",
      layers: "Capas",
      typography: "Texto",
      style: "Estilo",
      prompt: "Prompt",
      download: "Descargar",
      exporting: "Exportando...",
      loadingBanner: "Cargando banner...",
      bannerNotFound: "Banner no encontrado",
      bannerIdMissing: "Falta el ID del banner",
      loadError: "Error al cargar el banner",
      newText: "Nuevo texto",
      text: "Texto",
      font: "Fuente",
      weight: "Grosor",
      size: "Tamaño",
      spacing: "Espaciado",
      lineHeight: "Altura de linea",
      alignLeft: "Alinear izquierda",
      alignCenter: "Alinear centro",
      alignRight: "Alinear derecha",
      textBackground: "Fondo del texto",
      enableBackground: "Activar fondo",
      backgroundColor: "Color de fondo",
      opacity: "Opacidad",
      padding: "Relleno",
      borderRadius: "Radio de borde",
      aiEdit: "Editor AI",
      aiEditPrompt: "Describe cambios",
      aiEditPlaceholder: "Cambia el fondo a azul, agrega atardecer...",
      aiEditButton: "Aplicar AI",
      aiEditing: "AI editando...",
      aiEditSuccess: "Imagen editada",
      aiEditError: "Error de edicion AI",
      selectModel: "Seleccionar modelo",
      modelKlein: "FLUX.2 Klein",
      modelKleinDesc: "Regeneracion rapida con referencia",
      modelQwenEdit: "Qwen Edit",
      modelQwenEditDesc: "Edicion precisa de detalles",
    },
    settings: {
      title: "AJUSTES",
      description: "Configura los perfiles de estilo de generacion",
      profilesTitle: "Perfiles de estilo",
      loading: "Cargando perfiles...",
      error: "Error al cargar perfiles",
      name: "Nombre",
      energy: "Energia",
      artDirection: "Direccion artistica",
      camera: "Camara",
      lighting: "Iluminacion",
      grade: "Gradacion",
      texture: "Textura",
      composition: "Composicion",
      graphics: "Graficos",
      save: "Guardar",
      saving: "Guardando...",
      saved: "Guardado",
      reset: "Restablecer",
      default: "Por defecto",
      basicSection: "Básico",
      visualSection: "Efectos visuales",
      styleSection: "Estilo y procesamiento",
      unsavedChanges: "Cambios sin guardar",
      editingProfile: "Editando perfil",
      selectProfile: "Selecciona un perfil",
      selectProfileHint: "Haz clic en un perfil a la izquierda para editar",
      createCustom: "Crear estilo personalizado",
      customProfile: "Estilo personalizado",
      customKey: "Clave del estilo",
      customKeyHint: "Identificador único (letras latinas, sin espacios)",
      deleteProfile: "Eliminar",
      deleteConfirm: "¿Eliminar este estilo personalizado?",
      custom: "Personalizado",
    },
    styles: {
      minimalist: "Minimalista",
      bold: "Atrevido",
      elegant: "Elegante",
      modern: "Moderno",
      vibrant: "Vibrante",
      corporate: "Corporativo",
      promo: "Promo",
      retro: "Retro",
      tech: "Tech",
      flat: "Plano",
    },
    common: {
      loading: "Cargando...",
      error: "Error",
      save: "Guardar",
      cancel: "Cancelar",
      delete: "Eliminar",
      close: "Cerrar",
      backToGallery: "Volver a la galeria",
      retry: "Reintentar",
    },
    versionHistory: {
      title: "Historial",
      loading: "Cargando historial...",
      noVersions: "Sin historial de versiones",
      original: "Original",
      current: "Actual",
      versionsCount: "{count} versiones",
      deleteVersion: "Eliminar versión",
      deleteVersionConfirm: "¿Eliminar esta versión?",
      cannotDeleteCurrent: "No se puede eliminar la versión actual",
    },
    notifications: {
      title: "Notificaciones",
      bell: "Notificaciones",
      empty: "Sin notificaciones",
      markAllRead: "Marcar todo como leido",
      clearAll: "Borrar todo",
      justNow: "ahora",
    },
  },
}
