<script setup>
import { computed } from 'vue'
import { useComparadorStore } from '../stores/comparadorStore'
import { RotateCcw, ArrowLeft } from 'lucide-vue-next'

const store = useComparadorStore()
const res = computed(() => store.resultadoComparacion)
</script>

<template>
  <div class="pantalla-retro" v-if="res">
    <section class="bloque-resumen">
      <h3>Resumen general</h3>
      <div class="grid-metricas">
        <div class="pill-metrica">
          <div class="info-metrica">
            <span>
              Similitud Mixta Global:<br />
              <small class="desc-metrica">
                Balance entre significado y estructura de ambos diagramas.
              </small>
            </span>
          </div>
          <strong>{{ res.metricas.porcentaje_global }}%</strong>
        </div>

        <div class="pill-metrica">
          <div class="info-metrica">
            <span>
              Similitud Semántica:<br />
              <small class="desc-metrica">
                Coincidencia conceptual en nombres y significado.
              </small>
            </span>
          </div>
          <strong>{{ Math.round(res.metricas.similitud_semantica * 100) }}%</strong>
        </div>

        <div class="pill-metrica">
          <div class="info-metrica">
            <span>
              Similitud Estructural:<br />
              <small class="desc-metrica">
                Coincidencia en conexiones, cardinalidades y llaves.
              </small>
            </span>
          </div>
          <strong>{{ Math.round(res.metricas.similitud_estructural * 100) }}%</strong>
        </div>

        <div class="pill-metrica">
          <span>Entidades emparejadas:</span>
          <strong>{{ res.correspondencias.entidades.length }}</strong>
        </div>

        <div class="pill-metrica">
          <span>Asociaciones emparejadas:</span>
          <strong>{{ res.correspondencias.asociaciones.length }}</strong>
        </div>

        <div class="pill-metrica">
          <span>Divergencias detectadas:</span>
          <strong>
            {{
              res.divergencias.estructurales.length +
              res.divergencias.semanticas.length +
              res.divergencias.sintacticas.length
            }}
          </strong>
        </div>
      </div>
    </section>

    <div class="grid-dos-columnas-retro">
      <div class="caja-retro">
        <h4>Correspondencias principales</h4>
        <ul>
          <li v-for="(e, i) in res.correspondencias.entidades" :key="'ce' + i">
            Entidad <strong>{{ e.entidad_a.nombre }}</strong> ↔ <strong>{{ e.entidad_b.nombre }}</strong>
          </li>
          <li v-for="(r, i) in res.correspondencias.asociaciones" :key="'cr' + i">
            Asociación <strong>{{ r.asociacion_a.nombre }}</strong> ↔ <strong>{{ r.asociacion_b.nombre }}</strong> 
          </li>
        </ul>
      </div>

      <div class="caja-retro">
        <h4>Divergencias principales</h4>
        <ul>
          <li v-for="(d, i) in res.divergencias.estructurales.slice(0, 6)" :key="'de' + i">
            {{ d.mensaje }}
          </li>
          <li v-for="(s, i) in res.divergencias.semanticas" :key="'ds' + i">
            {{ s.mensaje }}
          </li>
        </ul>
      </div>
    </div>

    <section class="caja-retro conclusion">
      <h4>Conclusión</h4>
      <p>
        {{
          res.resumen_explicativo
            ?.replace(/\s*\(S_sem\)/g, '')
            .replace(/\s*\(S_est\)/g, '')
        }}
      </p>
    </section>


    <div class="barra-navegacion-retro">
      <div class="botones-izq">
        <button class="btn-secundario" @click="store.pasoActual = 'correspondencias'">
          <ArrowLeft :size="16" /> Regresar a correspondencias
        </button>
        <button class="btn-secundario" @click="store.pasoActual = 'divergencias'">
          <ArrowLeft :size="16" /> Regresar a divergencias
        </button>
      </div>
      <button class="btn-primario" @click="store.reiniciarTodo()">
        <RotateCcw :size="16" /> Nueva comparación
      </button>
    </div>
  </div>
</template>