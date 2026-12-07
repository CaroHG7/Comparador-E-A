<script setup>
import { ref, computed } from 'vue'
import { useComparadorStore } from '../stores/comparadorStore'
import { Link2, ArrowRight, Maximize2 } from 'lucide-vue-next'

const store = useComparadorStore()
const filtro = ref('todas') // 'todas' | 'relaciones' | 'atributos' | 'llaves'
const itemSeleccionado = ref(null)

const tarjetas = computed(() => {
  const corr = store.resultadoComparacion?.correspondencias
  if (!corr) return []
  const lista = []

  // Entidades (SEM-01, SEM-02)
  corr.entidades.forEach((e, i) => {
    lista.push({
      id: `ent_${i}`,
      categoria: 'entidades',
      titulo: `Entidades equivalentes: ${e.entidad_a.nombre} ↔ ${e.entidad_b.nombre}`,
      detalle: `Similitud combinada: ${Math.round(e.metricas.score_combinado * 100)}%`,
      explicacion: `Reglas ${e.reglas_aplicadas.join(', ')}: Se determinó correspondencia conceptual mediante '${e.metricas.criterio_sem_01}' (similitud terminológica ${Math.round(e.metricas.similitud_terminologica * 100)}%) y similitud contextual de atributos del ${Math.round(e.metricas.similitud_contextual_sem_02 * 100)}%.`,
    })
  })

  // Asociaciones (SEM-05)
  corr.asociaciones.forEach((r, i) => {
    lista.push({
      id: `rel_${i}`,
      categoria: 'relaciones',
      titulo: `Asociación equivalente: ${r.asociacion_a.nombre} ↔ ${r.asociacion_b.nombre}`,
      detalle: `Criterio: ${r.criterio}`,
      explicacion: `Regla ${r.regla}: Ambas asociaciones desempeñan un vínculo equivalente entre entidades correspondientes bajo el criterio '${r.criterio}' (similitud ${Math.round(r.similitud * 100)}%).`,
    })
  })

  // Atributos y Llaves primarias (EST-01, EST-04)
  corr.estructurales.forEach((s, i) => {
    const esLlave = s.regla === 'EST-04'
    lista.push({
      id: `est_${i}`,
      categoria: esLlave ? 'llaves' : 'atributos',
      titulo: esLlave ? 'Llave primaria equivalente' : 'Atributo equivalente',
      detalle: s.descripcion,
      explicacion: `Regla ${s.regla}: ${s.descripcion} Ambas propiedades conservan la misma función estructural y tipo de representación dentro de sus respectivas entidades.`,
    })
  })

  if (filtro.value === 'todas') return lista
  return lista.filter((t) => t.categoria === filtro.value)
})

const explicacionActiva = computed(() => {
  if (itemSeleccionado.value) return itemSeleccionado.value.explicacion
  return tarjetas.value[0]?.explicacion || 'Selecciona una correspondencia de la lista para ver su justificación detallada.'
})
</script>

<template>
  <div class="pantalla-analisis">
    <!-- Parte Superior: Esquema A y Esquema B lado a lado -->
    <div class="grid-comparacion-pdfs">
      <div class="mini-visor">
        <div class="mini-header">
          <span><strong>Esquema A:</strong> {{ store.archivoA?.name }}</span>
          <button class="btn-icono-sm" @click="store.abrirModalPdf(store.previewUrlA, 'Esquema A')">
            <Maximize2 :size="15" />
          </button>
        </div>
        <iframe :src="store.previewUrlA + '#toolbar=0'" class="visor-pdf-compacto"></iframe>
      </div>

      <div class="mini-visor">
        <div class="mini-header">
          <span><strong>Esquema B:</strong> {{ store.archivoB?.name }}</span>
          <button class="btn-icono-sm" @click="store.abrirModalPdf(store.previewUrlB, 'Esquema B')">
            <Maximize2 :size="15" />
          </button>
        </div>
        <iframe :src="store.previewUrlB + '#toolbar=0'" class="visor-pdf-compacto"></iframe>
      </div>
    </div>

    <!-- Parte Inferior: Correspondencias encontradas + Explicación -->
    <div class="panel-inferior-doble">
      <div class="columna-lista">
        <h3>Correspondencias encontradas</h3>
        <div class="filtros-pills">
          <button :class="['pill', { activo: filtro === 'todas' }]" @click="filtro = 'todas'">Todas</button>
          <button :class="['pill', { activo: filtro === 'relaciones' }]" @click="filtro = 'relaciones'">Relaciones</button>
          <button :class="['pill', { activo: filtro === 'atributos' }]" @click="filtro = 'atributos'">Atributos</button>
          <button :class="['pill', { activo: filtro === 'llaves' }]" @click="filtro = 'llaves'">Llaves primarias</button>
        </div>

        <div class="contenedor-tarjetas">
          <div
            v-for="item in tarjetas"
            :key="item.id"
            :class="['tarjeta-hallazgo', { seleccionada: itemSeleccionado?.id === item.id }]"
            @click="itemSeleccionado = item"
          >
            <Link2 :size="20" class="icono-hallazgo-ok" />
            <div>
              <strong>{{ item.titulo }}</strong>
              <p>{{ item.detalle }}</p>
            </div>
          </div>
          <p v-if="tarjetas.length === 0" class="vacio">No hay correspondencias en esta categoría.</p>
        </div>
      </div>

      <div class="columna-explicacion">
        <h3>Explicación</h3>
        <div class="caja-explicacion">
          <p>{{ explicacionActiva }}</p>
        </div>
        <div class="boton-siguiente-derecha">
          <button class="btn-primario" @click="store.pasoActual = 'divergencias'">
            Ir a divergencias
            <ArrowRight :size="18" />
          </button>
        </div>
      </div>
    </div>
  </div>
</template>