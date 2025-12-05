# 📊 Dashboard Endpoints - Formato Optimizado para Gráficos

## Actualización: Endpoints Devolviendo Datos en Formato de Gráficos

Los endpoints del dashboard ahora devuelven datos en un formato optimizado para librerías de gráficos como **Chart.js**, **ApexCharts**, etc.

---

## 📈 Endpoints Actualizados

### 1️⃣ **GET `/api/dashboard/tickets-mensuales-abiertos-cerrados/`**

**Propósito:** Obtener datos de tickets abiertos y cerrados por mes (gráfico anual)

**Respuesta Anterior ❌:**
```json
[
  {"mes_nombre": "Enero", "fecha_mes": "2025-01-01", "tickets_abiertos": 210, "tickets_cerrados": 180},
  {"mes_nombre": "Febrero", "fecha_mes": "2025-02-01", "tickets_abiertos": 240, "tickets_cerrados": 220}
]
```

**Respuesta Nueva ✅:**
```json
{
  "meses": ["Enero", "Febrero", "Marzo", "Abril", "Mayo", "Junio", "Julio", "Agosto", "Septiembre", "Octubre", "Noviembre", "Diciembre"],
  "data_abiertos": [210, 240, 260, 280, 300, 355, 380, 360, 390, 420, 440, 480],
  "data_cerrados": [180, 220, 245, 255, 270, 340, 360, 345, 370, 405, 430, 470]
}
```

**Uso en Chart.js:**
```javascript
const response = await fetch('/api/dashboard/tickets-mensuales-abiertos-cerrados/');
const data = await response.json();

const chart = new Chart(ctx, {
  type: 'line',
  data: {
    labels: data.meses,
    datasets: [
      {
        label: 'Tickets Abiertos',
        data: data.data_abiertos,
        borderColor: 'rgb(75, 192, 192)',
        tension: 0.1
      },
      {
        label: 'Tickets Cerrados',
        data: data.data_cerrados,
        borderColor: 'rgb(255, 99, 132)',
        tension: 0.1
      }
    ]
  }
});
```

---

### 2️⃣ **GET `/api/dashboard/tickets-semana-actual/`**

**Propósito:** Obtener datos de tickets creados por día en la semana actual

**Respuesta Anterior ❌:**
```json
[
  {"dia_nombre": "Lunes", "fecha": "2025-01-20", "tickets_creados": 5},
  {"dia_nombre": "Martes", "fecha": "2025-01-21", "tickets_creados": 8}
]
```

**Respuesta Nueva ✅:**
```json
{
  "dias": ["Lunes", "Martes", "Miércoles", "Jueves", "Viernes", "Sábado", "Domingo"],
  "data_tickets": [5, 8, 6, 9, 7, 3, 2]
}
```

**Uso en Chart.js:**
```javascript
const response = await fetch('/api/dashboard/tickets-semana-actual/');
const data = await response.json();

const chart = new Chart(ctx, {
  type: 'bar',
  data: {
    labels: data.dias,
    datasets: [{
      label: 'Tickets Creados',
      data: data.data_tickets,
      backgroundColor: 'rgba(54, 162, 235, 0.5)',
      borderColor: 'rgb(54, 162, 235)',
      borderWidth: 1
    }]
  }
});
```

---

### 3️⃣ **GET `/api/dashboard/tickets-por-estado/`**

**Propósito:** Obtener estadísticas de tickets agrupados por estado

**Respuesta Anterior ❌:**
```json
[
  {"estado": "Abierto", "cantidad_actual": 25, "cantidad_anterior": 20, "variacion_porcentual": 25.0},
  {"estado": "En Progreso", "cantidad_actual": 15, "cantidad_anterior": 18, "variacion_porcentual": -16.67}
]
```

**Respuesta Nueva ✅:**
```json
{
  "estados": ["Abierto", "En Progreso", "Cerrado"],
  "cantidad_actual": [25, 15, 60],
  "cantidad_anterior": [20, 18, 55],
  "variacion_porcentual": [25.0, -16.67, 9.09]
}
```

**Uso en Chart.js (Gráfico de Pastel):**
```javascript
const response = await fetch('/api/dashboard/tickets-por-estado/');
const data = await response.json();

const chart = new Chart(ctx, {
  type: 'doughnut',
  data: {
    labels: data.estados,
    datasets: [{
      label: 'Cantidad Actual',
      data: data.cantidad_actual,
      backgroundColor: ['#FF6384', '#36A2EB', '#FFCE56'],
      borderColor: ['#FF6384', '#36A2EB', '#FFCE56'],
      borderWidth: 1
    }]
  }
});
```

---

## 🎯 Endpoints Sin Cambios (Para Datos Detallados)

Estos endpoints devuelven listas de objetos detallados (no optimizadas para gráficos):

### `GET /api/dashboard/tickets-totals-mes/`
```json
{
  "total_mes": 100,
  "total_mes_anterior": 85,
  "variacion_percent": 17.6
}
```

### `GET /api/dashboard/tiempo-resolucion/`
```json
{
  "tiempo_prom_resolucion": "2.5 horas",
  "variacion_porcentual": 5.2,
  "tendencia": "arriba"
}
```

### `GET /api/dashboard/subconsultas-cantidad/`
```json
[
  {
    "consulta_nombre": "Soporte Técnico",
    "subconsulta_nombre": "Hardware",
    "cantidad_tickets": 15,
    "porcentaje": 12.5,
    "tiempo_promedio_resolucion": "2 horas"
  },
  ...
]
```

### `GET /api/dashboard/rendimiento-agentes/`
```json
[
  {
    "agente": "Juan García",
    "tickets_pendientes": 5,
    "tickets_resueltos": 45,
    "tiempo_promedio_resolucion": "1.5 horas"
  },
  ...
]
```

---

## 💡 Ventajas del Nuevo Formato

✅ **Directo para gráficos** - Formato nativo para Chart.js, ApexCharts, etc.  
✅ **Menos procesamiento frontend** - No necesita transformar datos  
✅ **Mejor rendimiento** - Menos lógica en JavaScript  
✅ **Código más limpio** - Sin loops para extraer valores  
✅ **Compatible con Vue, React, Angular** - Mismo formato para todos  

---

## 🔄 Comparación: Antes vs Después

### Procesamiento Anterior ❌
```javascript
// Hacía falta transformar los datos
const datos = await fetch('/api/dashboard/...');
const result = await datos.json();

const meses = result.map(item => item.mes_nombre);
const abiertos = result.map(item => item.tickets_abiertos);
const cerrados = result.map(item => item.tickets_cerrados);

// Ahora crear el gráfico con los arrays...
```

### Procesamiento Nuevo ✅
```javascript
// Datos listos para usar directamente
const datos = await fetch('/api/dashboard/...');
const { meses, data_abiertos, data_cerrados } = await datos.json();

// Usar directamente en el gráfico
```

---

## 📱 Ejemplos de Uso en Frontend

### Vue.js
```vue
<template>
  <canvas ref="chartCanvas"></canvas>
</template>

<script>
import Chart from 'chart.js';

export default {
  mounted() {
    this.loadChart();
  },
  methods: {
    async loadChart() {
      const response = await fetch('/api/dashboard/tickets-mensuales-abiertos-cerrados/');
      const { meses, data_abiertos, data_cerrados } = await response.json();
      
      new Chart(this.$refs.chartCanvas, {
        type: 'line',
        data: {
          labels: meses,
          datasets: [
            { label: 'Abiertos', data: data_abiertos },
            { label: 'Cerrados', data: data_cerrados }
          ]
        }
      });
    }
  }
}
</script>
```

### React
```jsx
import { useEffect, useState } from 'react';
import Chart from 'chart.js';

function Dashboard() {
  const [chartData, setChartData] = useState(null);
  
  useEffect(() => {
    fetch('/api/dashboard/tickets-mensuales-abiertos-cerrados/')
      .then(res => res.json())
      .then(data => setChartData(data));
  }, []);
  
  return (
    <canvas ref={(ref) => {
      if (ref && chartData) {
        new Chart(ref, {
          type: 'line',
          data: {
            labels: chartData.meses,
            datasets: [
              { label: 'Abiertos', data: chartData.data_abiertos },
              { label: 'Cerrados', data: chartData.data_cerrados }
            ]
          }
        });
      }
    }} />
  );
}
```

### Angular
```typescript
import { Component, OnInit } from '@angular/core';
import { HttpClient } from '@angular/common/http';
import Chart from 'chart.js';

@Component({
  selector: 'app-dashboard',
  template: '<canvas #chartCanvas></canvas>'
})
export class DashboardComponent implements OnInit {
  @ViewChild('chartCanvas') chartCanvas: ElementRef;
  
  constructor(private http: HttpClient) {}
  
  ngOnInit() {
    this.http.get('/api/dashboard/tickets-mensuales-abiertos-cerrados/')
      .subscribe((data: any) => {
        new Chart(this.chartCanvas.nativeElement, {
          type: 'line',
          data: {
            labels: data.meses,
            datasets: [
              { label: 'Abiertos', data: data.data_abiertos },
              { label: 'Cerrados', data: data.data_cerrados }
            ]
          }
        });
      });
  }
}
```

---

## 🔗 URLs de los Endpoints

```
GET /api/dashboard/tickets-mensuales-abiertos-cerrados/
GET /api/dashboard/tickets-semana-actual/
GET /api/dashboard/tickets-por-estado/
GET /api/dashboard/subconsultas-cantidad/
GET /api/dashboard/rendimiento-agentes/
GET /api/dashboard/tickets-totals-mes/
GET /api/dashboard/tiempo-resolucion/
```

---

## ✅ Resumen de Cambios

| Endpoint | Cambio | Beneficio |
|----------|--------|----------|
| `tickets-mensuales-abiertos-cerrados` | Arrays separados | Gráfico de líneas/áreas |
| `tickets-semana-actual` | Arrays separados | Gráfico de barras |
| `tickets-por-estado` | Arrays separados | Gráfico de pastel |
| Otros | Sin cambios | Datos detallados |

**Versión**: 2.2  
**Cambios**: Dashboard endpoints con formato optimizado para gráficos  
**Status**: ✅ Completado

