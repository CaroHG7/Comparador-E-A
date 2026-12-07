<script setup>
import { useComparadorStore } from '../stores/comparadorStore'
import { UploadCloud, FileText, Maximize2, RefreshCw, ArrowRight } from 'lucide-vue-next'

const store = useComparadorStore()

function onFileChange(lado, event) {
  const file = event.target.files[0]
  store.seleccionarArchivo(lado, file)
}
</script>

<template>
  <! pantalla 1: carga de esquemas >
  <div v-if="store.pasoActual === 'carga'" class="pantalla-centrada">
    <div class="grid-dos-columnas">
      <!-- Zona Esquema A -->
      <div class="tarjeta-carga">
        <h3>Carga el archivo PDF del esquema A:</h3>
        <label class="dropzone" :class="{ cargado: store.archivoA }">
          <input type="file" accept=".pdf" hidden @change="onFileChange('A', $event)" />
          <FileText v-if="store.archivoA" :size="48" class="icono-ok" />
          <UploadCloud v-else :size="48" class="icono-neutro" />
          <span class="texto-archivo">
            {{ store.archivoA ? store.archivoA.name : 'Seleccionar archivo PDF' }}
          </span>
        </label>
      </div>

      <!-- Zona Esquema B -->
      <div class="tarjeta-carga">
        <h3>Carga el archivo PDF del esquema B:</h3>
        <label class="dropzone" :class="{ cargado: store.archivoB }">
          <input type="file" accept=".pdf" hidden @change="onFileChange('B', $event)" />
          <FileText v-if="store.archivoB" :size="48" class="icono-ok" />
          <UploadCloud v-else :size="48" class="icono-neutro" />
          <span class="texto-archivo">
            {{ store.archivoB ? store.archivoB.name : 'Seleccionar archivo PDF' }}
          </span>
        </label>
      </div>
    </div>

    <div class="acciones-centro">
      <button
        class="btn-primario"
        :disabled="!store.archivoA || !store.archivoB"
        @click="store.irAVistaPrevia()"
      >
        Procesar esquemas
        <ArrowRight :size="18" />
      </button>
    </div>
  </div>

  <!-- pantalla 2: vista previa de esquemas -->
  <div v-else-if="store.pasoActual === 'vista-previa'" class="pantalla-centrada">
    <div class="grid-dos-columnas">
      <!-- Vista previa A -->
      <div class="tarjeta-preview">
        <div class="preview-header">
          <div>
            <h3>Vista previa diseño A</h3>
            <p class="subtexto">PDF cargado: <strong>{{ store.archivoA?.name }}</strong></p>
          </div>
          <button
            class="btn-icono"
            title="Ampliar vista"
            @click="store.abrirModalPdf(store.previewUrlA, 'Esquema A: ' + store.archivoA?.name)"
          >
            <Maximize2 :size="18" />
          </button>
        </div>

        <iframe :src="store.previewUrlA + '#toolbar=0'" class="visor-pdf"></iframe>

        <div class="preview-footer">
          <label class="btn-secundario">
            <RefreshCw :size="16" /> Cambiar archivo
            <input type="file" accept=".pdf" hidden @change="onFileChange('A', $event)" />
          </label>
        </div>
      </div>

      <!-- Vista previa B -->
      <div class="tarjeta-preview">
        <div class="preview-header">
          <div>
            <h3>Vista previa diseño B</h3>
            <p class="subtexto">PDF cargado: <strong>{{ store.archivoB?.name }}</strong></p>
          </div>
          <button
            class="btn-icono"
            title="Ampliar vista"
            @click="store.abrirModalPdf(store.previewUrlB, 'Esquema B: ' + store.archivoB?.name)"
          >
            <Maximize2 :size="18" />
          </button>
        </div>

        <iframe :src="store.previewUrlB + '#toolbar=0'" class="visor-pdf"></iframe>

        <div class="preview-footer">
          <label class="btn-secundario">
            <RefreshCw :size="16" /> Cambiar archivo
            <input type="file" accept=".pdf" hidden @change="onFileChange('B', $event)" />
          </label>
        </div>
      </div>
    </div>

    <div class="acciones-centro">
      <button class="btn-primario" @click="store.extraerAmbosDiagramas()">
        Iniciar extracción de elementos
        <ArrowRight :size="18" />
      </button>
    </div>
  </div>
</template>