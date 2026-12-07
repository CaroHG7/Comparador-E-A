<script setup>
import { ref, computed } from 'vue'
import { useComparadorStore } from '../stores/comparadorStore'
import { AlertTriangle, ArrowRight, Maximize2 } from 'lucide-vue-next'

const store = useComparadorStore()
const filtro = ref('todas') // 'todas' | 'relaciones' | 'atributos' | 'llaves' | 'cardinalidades' | 'participacion'
const itemSeleccionado = ref(null)

const tarjetas = computed(() => {
  const div = store.resultadoComparacion?.divergencias
  if (!div) return []
  const lista = []

  // Estructurales (EST-01 a EST-05)
  div.estructurales.forEach((d, i) => {
    let cat = 'atributos'
    if (d.categoria === 'identificadores') cat = 'llaves'
    else if (d.categoria === 'cardinalidad') cat = 'cardinalidades'
    else if (d.categoria === 'participacion') cat = 'participacion'
    else if (d.categoria === 'grado_asociacion' || d.categoria === 'participante_divergente') cat = 'relaciones'

    lista.push({
      id: `est_div_${i}`,
      categoria: cat,
      regla: d.regla,
      titulo: `[${d.regla}] ${d.elementos}`,
      mensaje: d.mensaje,
    })
  })

  // Semánticas (SEM-03, SEM-04)
  div.semanticas.forEach((s, i) => {
    lista.push({
      id: `sem_div_${i}`,
      categoria: 'relaciones',
      regla: s.regla,
      titulo: `[${s.regla}] ${s.elemento} (${s.origen})`,
      mensaje: s.mensaje,
    })
  })

  // Sintácticas (SIN-02, SIN-03)
  div.sintacticas.forEach((sin, i) => {
    lista.push({
      id: `sin_div_${i}`,
      categoria: 'llaves',
      regla: sin.regla,
      titulo: `[${sin.regla}] Omisión en notación`,
      mensaje: sin.mensaje,
    })
  })

  if (filtro.value === 'todas') return lista
  return lista.filter((t) => t.categoria === filtro.value)
})

const explicacionActiva = computed(() => {
  if (itemSeleccionado.value) return itemSeleccionado.value.mensaje
  return tarjetas.value[0]?.mensaje || 'Selecciona una divergencia de la izquierda para consultar su explicación.'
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

    <!-- Parte Inferior: Divergencias encontradas + Explicación -->
    <div class="panel-inferior-doble">
      <div class="columna-lista">
        <h3>Divergencias encontradas</h3>
        <div class="filtros-pills">
          <button :class="['pill', { activo: filtro === 'todas' }]" @click="filtro = 'todas'">Todas</button>
          <button :class="['pill', { activo: filtro === 'relaciones' }]" @click="filtro = 'relaciones'">Relaciones</button>
          <button :class="['pill', { activo: filtro === 'atributos' }]" @click="filtro = 'atributos'">Atributos</button>
          <button :class="['pill', { activo: filtro === 'llaves' }]" @click="filtro = 'llaves'">Llaves primarias</button>
          <button :class="['pill', { activo: filtro === 'cardinalidades' }]" @click="filtro = 'cardinalidades'">Cardinalidades</button>
          <button :class="['pill', { activo: filtro === 'participacion' }]" @click="filtro = 'participacion'">Participación</button>
        </div>

        <div class="contenedor-tarjetas">
          <div
            v-for="item in tarjetas"
            :key="item.id"
            :class="['tarjeta-hallazgo alerta', { seleccionada: itemSeleccionado?.id === item.id }]"
            @click="itemSeleccionado = item"
          >
            <AlertTriangle :size="20" class="icono-hallazgo-warn" />
            <div>
              <strong>{{ item.titulo }}</strong>
              <p>{{ item.mensaje }}</p>
            </div>
          </div>
          <p v-if="tarjetas.length === 0" class="vacio">No se detectaron divergencias en esta categoría.</p>
        </div>
      </div>

      <div class="columna-explicacion">
        <h3>Explicación</h3>
        <div class="caja-explicacion">
          <p>{{ explicacionActiva }}</p>
        </div>
        <div class="boton-siguiente-derecha">
          <button class="btn-primario" @click="store.pasoActual = 'retroalimentacion'">
            Ir a retroalimentación
            <ArrowRight :size="18" />
          </button>
        </div>
      </div>
    </div>
  </div>
</template>