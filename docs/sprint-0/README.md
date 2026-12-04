# Sprint 0 — Sprint cero

**Fechas estimadas:** 1 – 4 de octubre de 2026 · **Curso:** Desarrollo de Software I (Universidad del Valle, 2026-II)

Este documento reúne lo acordado y definido antes de empezar el Sprint 1. Los apartados marcados como **Completar** necesitan la información del equipo.

## 1\. Integrantes y perfiles

|Integrante|Perfil|Backend|Django|Frontend|React|
|-|-|-:|-:|-:|-:|
|Juan José Atuesta|Desarrollador|7|2|5|3|
|Nicol|Desarrolladora|5|5|5|1|
|Camilo Vivas|Desarrollador|6|2|6|1|
|María José|Diseñadora gráfica|4|2|6|1|
|Paula Murillo|Diseñadora gráfica|4|2|5|1|
|Sergio Patiño|Diseñador gráfico|5|2|4|1|

Las columnas de habilidades son el puntaje que usó el equipo para repartir el trabajo (hoja «Equipo y Roles» del Product Backlog).

### Criterio de asignación de historias

* Las historias con pantalla o diseño van a una de las tres duplas, con un diseñador siempre acompañado.
* Las historias solo de backend rotan entre los tres desarrolladores.
* Las asignaciones rotan dentro de cada sprint, de modo que ningún sprint lo carga una sola dupla.
* En los sprints de entrega participan los seis integrantes.

## 2\. Actividades del sprint cero

|Actividad|Dónde está|
|-|-|
|Conformación del equipo|Sección 1 de este documento|
|Definición de roles|Sección 2 de este documento|
|Product Backlog inicial (historias de usuario, criterios de aceptación y puntos)|[`docs/backlog/DomiPedidosX\_Backlog.xlsx`](../backlog/DomiPedidosX_Backlog.xlsx)|
|Plan del proyecto por sprints y distribución de tareas por integrante|Hoja «Release Plan» del mismo archivo|
|Configuración del repositorio|[`README.md`](../../README.md) de la raíz y [`.github/PULL\_REQUEST\_TEMPLATE.md`](../../.github/PULL_REQUEST_TEMPLATE.md)|
|Diseño de la base de datos|[`docs/diseno/`](../diseno/) (`ESQUEMA\_BASE\_DATOS.md`, `domipedidosx\_erd.mmd`)|
|Prototipos en Figma|**Completar:** pegar aquí el enlace a los prototipos|

## 3\. Plan de sprints

|Sprint|Nombre|Fechas estimadas|
|-|-|-|
|Sprint 0|Sprint cero|1 – 4 oct 2026|
|Sprint 1|Fundaciones|5 – 16 oct 2026|
|Sprint 2|La oferta de la sede|17 – 28 oct 2026|
|Sprint 3|El cliente compra|29 oct – 9 nov 2026|
|Sprint 4|Cocina y entrega (Entrega 1)|10 – 21 nov 2026|
|Sprint 5|Seguimiento y control de capacidad|22 nov – 3 dic 2026|
|Sprint 6|Analítica (Entrega 2)|4 – 13 dic 2026|

## 4\. Acuerdos de trabajo

**Ceremonias** (según el enunciado del curso): Sprint Planning al inicio de cada sprint (máximo 2 horas), Daily Scrum de 15 minutos o semanal de 1 hora, Sprint Review al final (1 hora) y Sprint Retrospective (45 minutos).

**Control de versiones** (según el `README.md` del repositorio):

* Ramas: `main` (estable, entregas), `develop` (integración) y `feature/<descripcion>` para cada trabajo.
* Nadie hace push directo a `main` ni a `develop`: siempre se abre un Pull Request con al menos una revisión.
* Los mensajes de commit son descriptivos, con el formato `tipo(módulo): descripción`, por ejemplo `feat(pedidos): crear pedido desde el carrito`.
* Cada Pull Request usa la plantilla del repositorio, con su lista de verificación.

**Estimación:** las historias se estiman en puntos mediante Planning Poker.

**Otros acuerdos:** Completar (medio de comunicación, horario de reuniones, tiempos de revisión de los Pull Requests, etc.).

## 5\. Definition of Done (propuesta)

> Esta lista resume cómo se ha trabajado en el repositorio. El equipo debe revisarla y aprobarla.

Una historia de usuario está terminada cuando:

* \[ ] Cumple todos sus criterios de aceptación.
* \[ ] El código está en un Pull Request con descripción y fue revisado por al menos otra persona.
* \[ ] Las pruebas automatizadas del backend pasan, y la historia tiene pruebas propias cuando cambia reglas de negocio.
* \[ ] Si cambia modelos, incluye sus migraciones.
* \[ ] Se probó localmente, con el backend y el frontend corriendo.
* \[ ] No se subieron secretos (`.env`, contraseñas ni claves).
* \[ ] La documentación afectada está actualizada.
* \[ ] Fue mezclada en `develop`.

