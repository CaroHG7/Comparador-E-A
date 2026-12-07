<script setup>
import { ref, computed } from 'vue'
import { useComparadorStore } from '../stores/comparadorStore'
import {
  ChevronDown,
  ChevronRight,
  CheckCircle2,
  Maximize2,
  Plus,
  Trash2,
} from 'lucide-vue-next'

const store = useComparadorStore()
const pestanaActiva = ref('A') // 'A' o 'B'
const desplegados = ref({})

const esquemaActual = computed(() =>
  pestanaActiva.value === 'A' ? store.diagramaA : store.diagramaB
)

const urlPdfActual = computed(() =>
  pestanaActiva.value === 'A' ? store.previewUrlA : store.previewUrlB
)

const nombrePdfActual = computed(() =>
  pestanaActiva.value === 'A'
    ? store.archivoA?.name || 'Esquema_A.pdf'
    : store.archivoB?.name || 'Esquema_B.pdf'
)

function alternarAcordeon(clave) {
  desplegados.value[clave] = !desplegados.value[clave]
}

function estaAbierto(clave) {
  return desplegados.value[clave] === undefined ? true : desplegados.value[clave]
}

function atributosDePropietario(propietarioId) {
  if (!esquemaActual.value) return []
  return esquemaActual.value.atributos.filter(
    (attr) => attr.propietario_id === propietarioId
  )
}

// ==================== ACCIONES SOBRE ENTIDADES Y ATRIBUTOS ====================
function agregarEntidad() {
  if (!esquemaActual.value) return
  const nuevoId = `ent_${Date.now()}`
  const num = esquemaActual.value.entidades.length + 1
  esquemaActual.value.entidades.push({
    id: nuevoId,
    nombre: `NUEVA_ENTIDAD_${num}`,
    tipo: 'fuerte',
  })
  desplegados.value[`${pestanaActiva.value}-${nuevoId}`] = true
}

function eliminarEntidad(entidadId) {
  if (!esquemaActual.value) return
  esquemaActual.value.entidades = esquemaActual.value.entidades.filter(
    (e) => e.id !== entidadId
  )
  esquemaActual.value.atributos = esquemaActual.value.atributos.filter(
    (a) => a.propietario_id !== entidadId
  )
  // Quitar la entidad de cualquier asociación donde participara
  esquemaActual.value.asociaciones.forEach((rel) => {
    rel.participantes = rel.participantes.filter(
      (p) => p.entidad_id !== entidadId
    )
    actualizarGradoAsociacion(rel)
  })
}

function agregarAtributo(propietarioId) {
  if (!esquemaActual.value) return
  esquemaActual.value.atributos.push({
    id: `attr_${Date.now()}`,
    nombre: 'nuevo_atributo',
    tipo: 'simple',
    propietario_id: propietarioId,
  })
}

function eliminarAtributo(atributoId) {
  if (!esquemaActual.value) return
  esquemaActual.value.atributos = esquemaActual.value.atributos.filter(
    (a) => a.id !== atributoId
  )
}

// ==================== ACCIONES SOBRE ASOCIACIONES ====================
function agregarAsociacion() {
  if (!esquemaActual.value) return
  const entidades = esquemaActual.value.entidades
  const ent1 = entidades[0]?.id || ''
  const ent2 = entidades[1]?.id || ent1
  const nuevoId = `rel_${Date.now()}`

  esquemaActual.value.asociaciones.push({
    id: nuevoId,
    nombre: 'nueva_asociacion',
    tipo: 'normal',
    grado: 'binaria',
    participantes: [
      { entidad_id: ent1, cardinalidad: '1', participacion: 'parcial', rol: null },
      { entidad_id: ent2, cardinalidad: 'N', participacion: 'parcial', rol: null },
    ],
  })
  desplegados.value[`${pestanaActiva.value}-${nuevoId}`] = true
}

function eliminarAsociacion(relId) {
  if (!esquemaActual.value) return
  esquemaActual.value.asociaciones = esquemaActual.value.asociaciones.filter(
    (r) => r.id !== relId
  )
  esquemaActual.value.atributos = esquemaActual.value.atributos.filter(
    (a) => a.propietario_id !== relId
  )
}

function agregarParticipante(rel) {
  if (!esquemaActual.value) return
  const primeraEntidad = esquemaActual.value.entidades[0]?.id || ''
  rel.participantes.push({
    entidad_id: primeraEntidad,
    cardinalidad: 'N',
    participacion: 'parcial',
    rol: null,
  })
  actualizarGradoAsociacion(rel)
}

function eliminarParticipante(rel, idx) {
  if (rel.participantes.length <= 2) return
  rel.participantes.splice(idx, 1)
  actualizarGradoAsociacion(rel)
}

function actualizarGradoAsociacion(rel) {
  const n = rel.participantes.length
  if (n <= 1) rel.grado = 'unaria'
  else if (n === 2) rel.grado = 'binaria'
  else if (n === 3) rel.grado = 'ternaria'
  else rel.grado = 'n-aria'
}
</script>

<template>
  <section class="layout-extraccion" v-if="esquemaActual">
    <!-- Panel izquierdo: Lista editable de elementos extraídos -->
    <aside class="panel-elementos">
      <div class="header-panel-elementos">
        <h3 class="titulo-panel" style="margin-bottom: 0;">Elementos extraídos</h3>
        <div class="acciones-agregar-elementos">
          <button
            type="button"
            class="btn-agregar-sm"
            title="Agregar una entidad manualmente"
            @click="agregarEntidad"
          >
            <Plus :size="14" /> Entidad
          </button>
          <button
            type="button"
            class="btn-agregar-sm"
            title="Agregar una asociación manualmente"
            @click="agregarAsociacion"
          >
            <Plus :size="14" /> Asociación
          </button>
        </div>
      </div>

      <!-- Selector Esquema A / Esquema B -->
      <div class="selector-esquema">
        <button
          :class="['tab-esq', { activo: pestanaActiva === 'A' }]"
          @click="pestanaActiva = 'A'"
        >
          Esquema A
        </button>
        <button
          :class="['tab-esq', { activo: pestanaActiva === 'B' }]"
          @click="pestanaActiva = 'B'"
        >
          Esquema B
        </button>
      </div>

      <div class="lista-acordeones">
        <!-- SECCIÓN: ENTIDADES -->
        <div class="separador-categoria">
          <span>Entidades ({{ esquemaActual.entidades.length }})</span>
        </div>

        <div
          v-for="(entidad, idx) in esquemaActual.entidades"
          :key="entidad.id"
          class="acordeon-item"
        >
          <div
            class="acordeon-header"
            @click="alternarAcordeon(`${pestanaActiva}-${entidad.id}`)"
          >
            <ChevronDown
              v-if="estaAbierto(`${pestanaActiva}-${entidad.id}`)"
              :size="17"
            />
            <ChevronRight v-else :size="17" />
            <span>
              Entidad {{ idx + 1 }}: <strong>{{ entidad.nombre }}</strong>
            </span>
            <span class="badge-tipo">{{ entidad.tipo }}</span>
          </div>

          <div
            v-if="estaAbierto(`${pestanaActiva}-${entidad.id}`)"
            class="acordeon-body"
          >
            <!-- Edición de nombre y tipo de entidad -->
            <div class="fila-edicion-cabecera">
              <input
                v-model="entidad.nombre"
                type="text"
                class="input-inline-nombre"
                placeholder="Nombre de entidad"
              />
              <select v-model="entidad.tipo" class="select-tipo-attr">
                <option value="fuerte">Fuerte</option>
                <option value="debil">Débil</option>
              </select>
              <button
                type="button"
                class="btn-eliminar-sm"
                title="Eliminar entidad"
                @click="eliminarEntidad(entidad.id)"
              >
                <Trash2 :size="14" />
              </button>
            </div>

            <div class="cabecera-sublista">
              <p class="subtitulo-attr" style="margin-bottom: 0;">Atributos</p>
              <button
                type="button"
                class="btn-link-agregar"
                @click="agregarAtributo(entidad.id)"
              >
                <Plus :size="12" /> Atributo
              </button>
            </div>

            <ul class="lista-atributos">
              <li
                v-for="attr in atributosDePropietario(entidad.id)"
                :key="attr.id"
                class="fila-atributo"
              >
                <input
                  v-model="attr.nombre"
                  type="text"
                  class="input-inline-attr"
                  placeholder="Nombre atributo"
                />
                <div class="controles-attr-der">
                  <select v-model="attr.tipo" class="select-tipo-attr">
                    <option value="simple">Simple</option>
                    <option value="llave_primaria">Llave primaria</option>
                    <option value="multivaluado">Multivaluado</option>
                    <option value="derivado">Derivado</option>
                    <option value="compuesto">Compuesto</option>
                  </select>
                  <button
                    type="button"
                    class="btn-eliminar-xs"
                    title="Eliminar atributo"
                    @click="eliminarAtributo(attr.id)"
                  >
                    <Trash2 :size="13" />
                  </button>
                </div>
              </li>
              <li
                v-if="atributosDePropietario(entidad.id).length === 0"
                class="sin-datos"
              >
                Sin atributos registrados
              </li>
            </ul>
          </div>
        </div>

        <!-- SECCIÓN: ASOCIACIONES -->
        <div class="separador-categoria" style="margin-top: 1rem;">
          <span>Asociaciones ({{ esquemaActual.asociaciones.length }})</span>
        </div>

        <div
          v-for="(rel, idx) in esquemaActual.asociaciones"
          :key="rel.id"
          class="acordeon-item"
        >
          <div
            class="acordeon-header"
            @click="alternarAcordeon(`${pestanaActiva}-${rel.id}`)"
          >
            <ChevronDown
              v-if="estaAbierto(`${pestanaActiva}-${rel.id}`)"
              :size="17"
            />
            <ChevronRight v-else :size="17" />
            <span>
              Asociación {{ idx + 1 }}: <strong>{{ rel.nombre }}</strong>
            </span>
            <span class="badge-tipo">{{ rel.grado }}</span>
          </div>

          <div
            v-if="estaAbierto(`${pestanaActiva}-${rel.id}`)"
            class="acordeon-body"
          >
            <!-- Edición de nombre y tipo de asociación -->
            <div class="fila-edicion-cabecera">
              <input
                v-model="rel.nombre"
                type="text"
                class="input-inline-nombre"
                placeholder="Nombre de asociación"
              />
              <select v-model="rel.tipo" class="select-tipo-attr">
                <option value="normal">Normal</option>
                <option value="identificadora">Identificadora</option>
              </select>
              <button
                type="button"
                class="btn-eliminar-sm"
                title="Eliminar asociación"
                @click="eliminarAsociacion(rel.id)"
              >
                <Trash2 :size="14" />
              </button>
            </div>

            <!-- Extremos conectados (Entidades, Cardinalidad y Participación) -->
            <div class="cabecera-sublista">
              <p class="subtitulo-attr" style="margin-bottom: 0;">
                Entidades conectadas y cardinalidad
              </p>
              <button
                type="button"
                class="btn-link-agregar"
                @click="agregarParticipante(rel)"
              >
                <Plus :size="12" /> Extremo
              </button>
            </div>

            <div class="lista-participantes">
              <div
                v-for="(part, pIdx) in rel.participantes"
                :key="pIdx"
                class="fila-participante"
              >
                <select
                  v-model="part.entidad_id"
                  class="select-entidad-part"
                  title="Entidad conectada"
                >
                  <option
                    v-for="ent in esquemaActual.entidades"
                    :key="ent.id"
                    :value="ent.id"
                  >
                    {{ ent.nombre }}
                  </option>
                </select>

                <select
                  v-model="part.cardinalidad"
                  class="select-card-part"
                  title="Cardinalidad"
                >
                  <option value="1">1</option>
                  <option value="N">N</option>
                  <option value="M">M</option>
                </select>

                <select
                  v-model="part.participacion"
                  class="select-tipo-attr"
                  title="Tipo de participación"
                >
                  <option value="parcial">Parcial</option>
                  <option value="total">Total</option>
                </select>

                <button
                  v-if="rel.participantes.length > 2"
                  type="button"
                  class="btn-eliminar-xs"
                  title="Quitar participante"
                  @click="eliminarParticipante(rel, pIdx)"
                >
                  <Trash2 :size="13" />
                </button>
              </div>
            </div>
          </div>
        </div>
      </div>
    </aside>

    <!-- Panel derecho: Diagrama visual y botón Confirmar -->
    <div class="panel-diagrama-extraccion">
      <div class="preview-header">
        <div>
          <h3>Esquema conceptual {{ pestanaActiva }} cargado</h3>
          <p class="subtexto">
            Archivo: <strong>{{ nombrePdfActual }}</strong>
          </p>
        </div>
        <button
          class="btn-icono"
          title="Ampliar diagrama"
          @click="store.abrirModalPdf(urlPdfActual, `Esquema ${pestanaActiva}`)"
        >
          <Maximize2 :size="18" />
        </button>
      </div>

      <iframe
        :src="urlPdfActual"
        class="visor-pdf-grande"
        title="Visor de diagrama extraído"
      ></iframe>

      <div class="barra-confirmar">
        <p class="nota-ayuda">
          Verifica o ajusta entidades, atributos, asociaciones y cardinalidades de ambos esquemas antes de ejecutar la comparación.
        </p>
        <button class="btn-primario" @click="store.ejecutarComparacion()">
          <CheckCircle2 :size="18" />
          <span>Confirmar y comparar</span>
        </button>
      </div>
    </div>
  </section>
</template>