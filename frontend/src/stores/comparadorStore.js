import { defineStore } from 'pinia'

const API_BASE = 'http://127.0.0.1:8000/api/diagramas'

export const useComparadorStore = defineStore('comparador', {
  state: () => ({
    pasoActual: 'carga',

    archivoA: null,
    archivoB: null,
    previewUrlA: null,
    previewUrlB: null,

    diagramaA: null,
    diagramaB: null,

    resultadoComparacion: null,

    cargando: false,
    mensajeCarga: '',
    error: null,
    modalPdfUrl: null,
    modalTitulo: '',
  }),

  actions: {
    seleccionarArchivo(lado, file) {
      if (!file) return
      if (lado === 'A') {
        if (this.previewUrlA) URL.revokeObjectURL(this.previewUrlA)
        this.archivoA = file
        this.previewUrlA = URL.createObjectURL(file)
      } else {
        if (this.previewUrlB) URL.revokeObjectURL(this.previewUrlB)
        this.archivoB = file
        this.previewUrlB = URL.createObjectURL(file)
      }
      this.error = null
    },

    irAVistaPrevia() {
      if (!this.archivoA || !this.archivoB) {
        this.error = 'Por favor selecciona ambos archivos PDF (Esquema A y Esquema B).'
        return
      }
      this.pasoActual = 'vista-previa'
    },

    abrirModalPdf(url, titulo) {
      this.modalPdfUrl = url
      this.modalTitulo = titulo
    },

    cerrarModalPdf() {
      this.modalPdfUrl = null
      this.modalTitulo = ''
    },

    async extraerAmbosDiagramas() {
      this.cargando = true
      this.error = null
      try {
        this.mensajeCarga = 'Extrayendo elementos conceptuales del Esquema A...'
        const formDataA = new FormData()
        formDataA.append('archivo', this.archivoA)
        const respA = await fetch(`${API_BASE}/extraer`, { method: 'POST', body: formDataA })
        if (!respA.ok) throw new Error((await respA.json()).detail || 'Error al extraer Esquema A')
        this.diagramaA = await respA.json()

        this.mensajeCarga = 'Extrayendo elementos conceptuales del Esquema B...'
        const formDataB = new FormData()
        formDataB.append('archivo', this.archivoB)
        const respB = await fetch(`${API_BASE}/extraer`, { method: 'POST', body: formDataB })
        if (!respB.ok) throw new Error((await respB.json()).detail || 'Error al extraer Esquema B')
        this.diagramaB = await respB.json()

        this.pasoActual = 'extraccion'
      } catch (err) {
        this.error = err.message
      } finally {
        this.cargando = false
        this.mensajeCarga = ''
      }
    },

    async ejecutarComparacion(alpha = 0.5) {
      this.cargando = true
      this.mensajeCarga = 'Evaluando reglas sintácticas, semánticas y estructurales...'
      this.error = null
      try {
        const resp = await fetch(`${API_BASE}/comparar`, {
          method: 'POST',
          headers: { 'Content-Type': 'application/json' },
          body: JSON.stringify({
            diagrama_a: this.diagramaA,
            diagrama_b: this.diagramaB,
            alpha,
          }),
        })
        if (!resp.ok) throw new Error((await resp.json()).detail || 'Error al comparar diagramas')
        this.resultadoComparacion = await resp.json()
        this.pasoActual = 'correspondencias'
      } catch (err) {
        this.error = err.message
      } finally {
        this.cargando = false
        this.mensajeCarga = ''
      }
    },

    reiniciarTodo() {
      if (this.previewUrlA) URL.revokeObjectURL(this.previewUrlA)
      if (this.previewUrlB) URL.revokeObjectURL(this.previewUrlB)
      this.archivoA = null
      this.archivoB = null
      this.previewUrlA = null
      this.previewUrlB = null
      this.diagramaA = null
      this.diagramaB = null
      this.resultadoComparacion = null
      this.error = null
      this.pasoActual = 'carga'
    },
  },
})