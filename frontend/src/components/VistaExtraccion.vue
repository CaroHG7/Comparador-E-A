<script setup>
import { ref, computed } from 'vue'
import { useComparadorStore } from '../stores/comparadorStore'
import { ChevronDown, ChevronRight, CheckCircle, Maximize2 } from 'lucide-vue-next'

const store = useComparadorStore()
const esquemaActivo = ref('A') 
const abiertas = ref({})

const diagramaActual = computed(() =>
  esquemaActivo.value === 'A' ? store.diagramaA : store.diagramaB
)
const previewActual = computed(() =>
  esquemaActivo.value === 'A' ? store.previewUrlA : store.previewUrlB
)

function toggleEntidad(id) {
  abiertas.value[id] = abiertas.value[id] === false ? true : false
}

function atributosDe(entidadId) {
  return (diagramaActual.value?.atributos || []).filter(
    (a) => a.propietario_id === entidadId
  )
}

function nombreEntidad(id) {
  const ent = (diagramaActual.value?.entidades || []).find((e) => e.id === id)
  return ent ? ent.nombre : id
}

function etiquetaTipoAtributo(tipo) {
  const mapa = {
    llave_primaria: 'Llave primaria',
    multivaluado: 'Multivaluado',
    derivado: 'Derivado',
    compuesto: 'Compuesto',
    simple: 'Simple',
  }
  return mapa[tipo] || tipo
}
</script>

<template>
  <div class="layout-extraccion">
    <aside class="panel-elementos">
      <div class="selector-esquema">
        <button
          :class="['tab-esq', { activo: esquemaActivo === 'A' }]"
          @click="esquemaActivo = 'A'"
        >
          Esquema A
        </button>
        <button
          :class="['tab-esq', { activo: esquemaActivo === 'B' }]"
          @click="esquemaActivo = 'B'"
        >
          Esquema B
        </button>
      </div>

      <h3 class="titulo-panel">Elementos extraídos</h3>

      <div class="lista-acordeones">
        <div
          v-for="(ent, idx) in diagramaActual?.entidades"
          :key="ent.id"
          class="acordeon-item"
        >
          <div class="acordeon-header" @click="toggleEntidad(ent.id)">
            <component :is="abiertas[ent.id] === false ? ChevronRight : ChevronDown" :size="18" />
            <span><strong>Entidad {{ idx + 1 }}:</strong> {{ ent.nombre }}</span>
            <span class="badge-tipo">{{ ent.tipo }}</span>
          </div>

          <div v-show="abiertas[ent.id] !== false" class="acordeon-body">
            <p class="subtitulo-attr">Atributos:</p>
            <ul class="lista-atributos">
              <li v-for="attr in atributosDe(ent.id)" :key="attr.id" class="fila-atributo">
                <span>• {{ attr.nombre }}</span>
                <select v-model="attr.tipo" class="select-tipo-attr" title="Confirmar o ajustar tipo de atributo">
                  <option value="simple">Simple</option>
                  <option value="llave_primaria">Llave primaria</option>
                  <option value="multivaluado">Multivaluado</option>
                  <option value="derivado">Derivado</option>
                  <option value="compuesto">Compuesto</option>
                </select>
              </li>
            </ul>
          </div>
        </div>

        <div
          v-for="(rel, idx) in diagramaActual?.asociaciones"
          :key="rel.id"
          class="acordeon-item"
        >
          <div class="acordeon-header" @click="toggleEntidad(rel.id)">
            <component :is="abiertas[rel.id] === false ? ChevronRight : ChevronDown" :size="18" />
            <span><strong>Asociación {{ idx + 1 }}:</strong> {{ rel.nombre }}</span>
            <span class="badge-tipo">{{ rel.grado }}</span>
          </div>
          <div v-show="abiertas[rel.id] !== false" class="acordeon-body">
            <ul class="lista-atributos">
              <li v-for="(p, i) in rel.participantes" :key="i">
                • {{ nombreEntidad(p.entidad_id) }} — Cardinalidad: <strong>{{ p.cardinalidad }}</strong> ({{ p.participacion }})
              </li>
            </ul>
          </div>
        </div>
      </div>
    </aside>

    <!-- Panel Derecho: esquema cargado + botón confirmar -->
    <section class="panel-diagrama-extraccion">
      <div class="preview-header">
        <h3>Esquema conceptual {{ esquemaActivo }} cargado ({{ diagramaActual?.nombre_archivo }})</h3>
        <button
          class="btn-icono"
          @click="store.abrirModalPdf(previewActual, 'Esquema ' + esquemaActivo)"
        >
          <Maximize2 :size="18" />
        </button>
      </div>

      <iframe :src="previewActual + '#toolbar=0'" class="visor-pdf-grande"></iframe>

      <div class="barra-confirmar">
        <p class="nota-ayuda">
          Verifica los elementos y tipos extraídos de ambos esquemas antes de iniciar la comparación.
        </p>
        <button class="btn-primario" @click="store.ejecutarComparacion(0.5)">
          <CheckCircle :size="18" />
          Confirmar y comparar
        </button>
      </div>
    </section>
  </div>
</template>