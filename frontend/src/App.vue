<script setup>
import { computed } from 'vue'
import { useComparadorStore } from './stores/comparadorStore'
import { ArrowLeft, X, Loader2, Layers, Check } from 'lucide-vue-next'
import VistaCargaYPreview from './components/VistaCargaYPreview.vue'
import VistaExtraccion from './components/VistaExtraccion.vue'
import VistaCorrespondencias from './components/VistaCorrespondencias.vue'
import VistaDivergencias from './components/VistaDivergencias.vue'
import VistaRetroalimentacion from './components/VistaRetroalimentacion.vue'

const store = useComparadorStore()

const etapas = [
  { id: 'carga', label: '1. Carga' },
  { id: 'vista-previa', label: '2. Revisión PDF' },
  { id: 'extraccion', label: '3. Extracción' },
  { id: 'correspondencias', label: '4. Correspondencias' },
  { id: 'divergencias', label: '5. Divergencias' },
  { id: 'retroalimentacion', label: '6. Retroalimentación' },
]

const indiceActual = computed(() =>
  etapas.findIndex((e) => e.id === store.pasoActual)
)

const etiquetaEtapa = computed(() => {
  const encontrada = etapas[indiceActual.value]
  return encontrada ? encontrada.label.replace(/^\d+\.\s*/, '') : 'Carga'
})

function retroceder() {
  if (indiceActual.value > 0) {
    store.pasoActual = etapas[indiceActual.value - 1].id
  }
}

function irAEtapa(etapaId, idx) {
  if (idx <= indiceActual.value) {
    store.pasoActual = etapaId
  }
}
</script>

<template>
  <div class="app-contenedor">
    <header class="topbar">
        <div class="topbar-izq">
          <button
            v-if="store.pasoActual !== 'carga'"
            class="btn-back"
            title="Regresar al paso anterior"
            @click="retroceder"
          >
            <ArrowLeft :size="18" />
            <span>Anterior</span>
          </button>
        </div>

        <div class="topbar-centro">
          <h1 class="topbar-titulo">COMPARADOR DE ESQUEMAS ENTIDAD–ASOCIACIÓN</h1>
        </div>

        <div class="topbar-der">
          <span class="badge-etapa">{{ etiquetaEtapa }}</span>
        </div>
      </header>

    <!-- Barra de progreso (Stepper) -->
    <nav class="stepper-bar" aria-label="Progreso del análisis">
      <div class="stepper-contenedor">
        <button
          v-for="(etapa, idx) in etapas"
          :key="etapa.id"
          type="button"
          :disabled="idx > indiceActual"
          :class="[
            'step-item',
            {
              activo: idx === indiceActual,
              completado: idx < indiceActual,
              bloqueado: idx > indiceActual,
            },
          ]"
          @click="irAEtapa(etapa.id, idx)"
        >
          <span class="step-circulo">
            <Check v-if="idx < indiceActual" :size="13" />
            <span v-else>{{ idx + 1 }}</span>
          </span>
          <span class="step-texto">{{ etapa.label.replace(/^\d+\.\s*/, '') }}</span>
        </button>
      </div>
    </nav>


    <div v-if="store.error" class="banner-error">
      <span>{{ store.error }}</span>
      <button @click="store.error = null" aria-label="Cerrar alerta">✕</button>
    </div>

    
    <div v-if="store.cargando" class="overlay-carga">
      <div class="caja-carga">
        <div class="spinner-aro">
          <Loader2 :size="36" class="spin" />
        </div>
        <h4>Procesando análisis conceptual</h4>
        <p>{{ store.mensajeCarga }}</p>
      </div>
    </div>

    <main class="contenido-principal">
      <VistaCargaYPreview v-if="store.pasoActual === 'carga' || store.pasoActual === 'vista-previa'" />
      <VistaExtraccion v-else-if="store.pasoActual === 'extraccion'" />
      <VistaCorrespondencias v-else-if="store.pasoActual === 'correspondencias'" />
      <VistaDivergencias v-else-if="store.pasoActual === 'divergencias'" />
      <VistaRetroalimentacion v-else-if="store.pasoActual === 'retroalimentacion'" />
    </main>

  
    <footer class="footer-academico">
      <span>Método Computacional para la Comparación Semántica de Diagramas Entidad–Asociación con Retroalimentación Explicable</span>
    </footer>

    <div v-if="store.modalPdfUrl" class="modal-fullscreen" @click.self="store.cerrarModalPdf()">
      <div class="modal-contenido">
        <div class="modal-header">
          <h3>{{ store.modalTitulo }}</h3>
          <button class="btn-cerrar-modal" @click="store.cerrarModalPdf()" title="Cerrar vista ampliada">
            <X :size="20" />
          </button>
        </div>
        <iframe :src="store.modalPdfUrl" class="visor-fullscreen"></iframe>
      </div>
    </div>
  </div>
</template>