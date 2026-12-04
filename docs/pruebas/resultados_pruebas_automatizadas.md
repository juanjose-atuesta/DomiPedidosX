# Resultados de las pruebas automatizadas del backend

Anexo de [`casos_de_prueba.md`](casos_de_prueba.md). Lista cada prueba automatizada con su resultado.

- **Fecha de ejecución:** 4 de diciembre de 2026
- **Rama:** `develop`
- **Entorno:** Python 3.12, Django 6.1.3, Django REST Framework 3.18.3, pytest 9.2.0, SQLite en memoria
- **Comando:** `python -m pytest apps/<módulo>` (desde `backend/`)

## Resumen por módulo

| Módulo | Qué cubre | Pruebas | Aprobadas | Falladas | Tiempo (s) |
|---|---|---:|---:|---:|---:|
| `usuarios` | Registro, login, roles, perfil, direcciones, personal y activación de cuentas | 92 | 92 | 0 | 86 |
| `negocios` | Negocio (tenant) del administrador y parámetros del negocio | 35 | 35 | 0 | 67 |
| `sedes` | Sedes, horarios de atención y feriados | 23 | 23 | 0 | 32 |
| `menu` | Categorías, productos, opciones, combos y catálogo por sede | 31 | 31 | 0 | 40 |
| `inventario` | Existencias por sede, bloqueo de agotados y alertas de stock | 10 | 10 | 0 | 15 |
| `cobertura` | Zonas de cobertura, tarifas, pedido mínimo y franjas de capacidad | 24 | 24 | 0 | 27 |
| `pedidos` | Carrito/cotización, creación, estados, cancelación, capacidad y sede alterna | 115 | 115 | 0 | 164 |
| `repartos` | Repartidores, asignación manual y automática, ubicación | 15 | 15 | 0 | 37 |
| `promociones` | Promociones, vigencia y cupo máximo diario | 19 | 19 | 0 | 31 |
| `notificaciones` | Correos por evento, configuración y alertas administrativas | 31 | 31 | 0 | 52 |
| `reportes` | Reportes de ventas por sede/zona, ocupación de cocinas y analítica | 16 | 16 | 0 | 11 |
| `core` | Utilidades comunes y documentación de la API (Swagger) | 8 | 8 | 0 | 9 |
| **Total** | | **419** | **419** | **0** | **572** |

## Módulo `usuarios`

### Pruebas de funciones

| Caso de prueba | Resultado |
|---|---|
| Token incluye rol y expira en 60 min[operador] | ✅ Aprobada |
| Token incluye rol y expira en 60 min[cocina] | ✅ Aprobada |
| Token incluye rol y expira en 60 min[repartidor] | ✅ Aprobada |
| Cuenta desactivada | ✅ Aprobada |
| Mensaje generico en credenciales incorrectas | ✅ Aprobada |
| Cuenta desactivada con clave mala no revela estado | ✅ Aprobada |
| Cada rol accede a su modulo[operador] | ✅ Aprobada |
| Cada rol accede a su modulo[cocina] | ✅ Aprobada |
| Cada rol accede a su modulo[repartidor] | ✅ Aprobada |
| Rol no accede a modulos ajenos[operador] | ✅ Aprobada |
| Rol no accede a modulos ajenos[cocina] | ✅ Aprobada |
| Rol no accede a modulos ajenos[repartidor] | ✅ Aprobada |
| Cliente no accede a modulos del personal | ✅ Aprobada |
| Sin token no accede | ✅ Aprobada |

### Registro Cliente

| Caso de prueba | Resultado |
|---|---|
| Campos sensibles ignorados | ✅ Aprobada |
| Contrasena debil | ✅ Aprobada |
| Contrasenas no coinciden | ✅ Aprobada |
| Email duplicado sin distinguir mayusculas | ✅ Aprobada |
| Registro exitoso | ✅ Aprobada |

### Login

| Caso de prueba | Resultado |
|---|---|
| Login contrasena incorrecta | ✅ Aprobada |
| Login email con mayusculas | ✅ Aprobada |
| Login email inexistente mismo mensaje | ✅ Aprobada |
| Login exitoso | ✅ Aprobada |
| Login usuario inactivo | ✅ Aprobada |

### Refresh

| Caso de prueba | Resultado |
|---|---|
| Refresh exitoso | ✅ Aprobada |
| Refresh token invalido | ✅ Aprobada |

### Me

| Caso de prueba | Resultado |
|---|---|
| Me con token alterado | ✅ Aprobada |
| Me con token valido | ✅ Aprobada |
| Me incluye solo sedes activas asignadas | ✅ Aprobada |
| Me sin token | ✅ Aprobada |

### Gestion Usuarios Admin

| Caso de prueba | Resultado |
|---|---|
| Admin desactiva personal de su negocio | ✅ Aprobada |
| Admin no gestiona a un cliente | ✅ Aprobada |
| Admin no se quita el acceso a si mismo | ✅ Aprobada |
| Cambiar rol invalido da 400 | ✅ Aprobada |
| Cambiar rol sincroniza is staff | ✅ Aprobada |
| Pasar a cliente lo saca del negocio | ✅ Aprobada |
| Staff sin rol admin no cambia roles ni desactiva | ✅ Aprobada |

### Registro Personal

| Caso de prueba | Resultado |
|---|---|
| Admin crea otro admin sin sedes | ✅ Aprobada |
| Admin crea personal operativo con sedes | ✅ Aprobada |
| Cliente no puede usar el endpoint | ✅ Aprobada |
| Email duplicado sin distinguir mayusculas | ✅ Aprobada |
| No permite crear clientes | ✅ Aprobada |
| Personal operativo sin sedes da 400 | ✅ Aprobada |
| Repartidor crea su perfil automaticamente | ✅ Aprobada |
| Sede inexistente o inactiva da 400 | ✅ Aprobada |
| Sin token da 401 | ✅ Aprobada |

### Password Reset

| Caso de prueba | Resultado |
|---|---|
| Confirmacion con contrasena debil da 400 | ✅ Aprobada |
| Confirmacion con token alterado da 400 | ✅ Aprobada |
| Confirmacion con token expirado da 400 | ✅ Aprobada |
| Confirmacion con uid invalido da 400 | ✅ Aprobada |
| Confirmacion exitosa cambia la contrasena | ✅ Aprobada |
| Solicitud con correo existente envia email | ✅ Aprobada |
| Solicitud con correo inexistente no revela ni envia | ✅ Aprobada |
| Token expira a los 30 minutos | ✅ Aprobada |

### Actualizar Perfil

| Caso de prueba | Resultado |
|---|---|
| Patch actualiza nombre apellido y telefono | ✅ Aprobada |
| Patch ignora email rol e is staff | ✅ Aprobada |
| Patch parcial solo actualiza el campo enviado | ✅ Aprobada |
| Patch sin token da 401 | ✅ Aprobada |

### Direcciones

| Caso de prueba | Resultado |
|---|---|
| Editar direccion | ✅ Aprobada |
| Eliminar es logico y libera el cupo de principal | ✅ Aprobada |
| No se toca la direccion de otro usuario | ✅ Aprobada |
| Segunda principal reemplaza a la anterior | ✅ Aprobada |

### Cliente Busqueda

| Caso de prueba | Resultado |
|---|---|
| Cliente con compras se busca por nombre y apellido | ✅ Aprobada |
| Cliente nuevo se encuentra con datos exactos | ✅ Aprobada |
| Incluye solo direcciones activas | ✅ Aprobada |
| No devuelve clientes inactivos | ✅ Aprobada |
| Otros roles no acceden | ✅ Aprobada |
| Sin compras no se lista por nombre | ✅ Aprobada |

### Bloqueo Login

| Caso de prueba | Resultado |
|---|---|
| Al vencer el bloqueo entra y se reinicia | ✅ Aprobada |
| Correo inexistente no bloquea nada | ✅ Aprobada |
| Cuatro fallos no bloquean y un acierto reinicia el contador | ✅ Aprobada |
| Durante el bloqueo ni la clave correcta entra | ✅ Aprobada |
| Quinto fallo bloquea 15 minutos con mensaje claro | ✅ Aprobada |

### Activacion Personal

| Caso de prueba | Resultado |
|---|---|
| Activar define la clave y permite iniciar sesion | ✅ Aprobada |
| Con el interruptor activo crear personal devuelve el enlace | ✅ Aprobada |
| Con el interruptor activo reenviar devuelve el enlace nuevo | ✅ Aprobada |
| Con el interruptor apagado no se devuelve el enlace | ✅ Aprobada |
| Crear personal envia enlace y la cuenta no tiene clave | ✅ Aprobada |
| El enlace es de un solo uso | ✅ Aprobada |
| El enlace vence a las 24 horas | ✅ Aprobada |
| Reenviar invalida el enlace anterior | ✅ Aprobada |
| Token inventado y clave debil dan 400 | ✅ Aprobada |

### Desactivar Cuenta Cliente

| Caso de prueba | Resultado |
|---|---|
| Desactiva conserva pedidos y bloquea el login | ✅ Aprobada |
| El personal no usa este endpoint | ✅ Aprobada |
| El token abierto deja de servir | ✅ Aprobada |
| Exige la contrasena | ✅ Aprobada |

### Registro Rapido Cliente

| Caso de prueba | Resultado |
|---|---|
| Cocina y clientes no registran | ✅ Aprobada |
| El cliente registrado recibe el pedido telefonico | ✅ Aprobada |
| No repite telefono ni correo | ✅ Aprobada |
| Registra con correo opcional | ✅ Aprobada |
| Registra con nombre y telefono sin correo | ✅ Aprobada |
| Telefono debe tener 10 digitos | ✅ Aprobada |

## Módulo `negocios`

### Registro Negocio

| Caso de prueba | Resultado |
|---|---|
| Correo repetido tiene mensaje claro | ✅ Aprobada |
| Crea negocio y admin responsable | ✅ Aprobada |
| Datos invalidos no crean negocio | ✅ Aprobada |
| El cuerpo no puede elegir otro negocio ni rol | ✅ Aprobada |
| Login devuelve el negocio | ✅ Aprobada |

### Aislamiento Lectura

| Caso de prueba | Resultado |
|---|---|
| Categorias y productos | ✅ Aprobada |
| Clientes de otro negocio no se listan | ✅ Aprobada |
| El personal no ve otro negocio aunque lo pida | ✅ Aprobada |
| El publico filtra el menu por negocio | ✅ Aprobada |
| El publico ve las sedes de todos los negocios | ✅ Aprobada |
| Inventario | ✅ Aprobada |
| Negocio inactivo desaparece del publico | ✅ Aprobada |
| Pedidos | ✅ Aprobada |
| Personal | ✅ Aprobada |
| Personal sin negocio no ve nada | ✅ Aprobada |
| Producto oculto de otro negocio no se ve | ✅ Aprobada |
| Promociones | ✅ Aprobada |
| Sedes | ✅ Aprobada |

### Aislamiento Escritura

| Caso de prueba | Resultado |
|---|---|
| Admin de negocio no actua sobre pedidos ajenos | ✅ Aprobada |
| Cliente compra en cualquier negocio | ✅ Aprobada |
| Cliente no mezcla productos de otro negocio | ✅ Aprobada |
| El mismo codigo de promocion sirve en dos negocios | ✅ Aprobada |
| Lo creado queda en el negocio de quien lo crea | ✅ Aprobada |
| No enlaza recursos de otro negocio | ✅ Aprobada |
| No modifica recursos de otro negocio | ✅ Aprobada |
| Personal nuevo queda en el negocio y solo usa sus sedes | ✅ Aprobada |
| Promocion no se asigna a sede ajena | ✅ Aprobada |

### Porcentaje Alerta Capacidad

| Caso de prueba | Resultado |
|---|---|
| Admin edita y aplica a todas sus sedes | ✅ Aprobada |
| La base de datos impide valores invalidos | ✅ Aprobada |
| Limites validos | ✅ Aprobada |
| Mensaje de rango | ✅ Aprobada |
| No afecta a otro negocio | ✅ Aprobada |
| Por defecto es 80 | ✅ Aprobada |
| Rechaza fuera de rango o no entero | ✅ Aprobada |
| Solo el admin | ✅ Aprobada |

## Módulo `sedes`

### Sede Gestion

| Caso de prueba | Resultado |
|---|---|
| Admin crea sede con horarios validos | ✅ Aprobada |
| Admin desactiva sede sin borrar registro | ✅ Aprobada |
| Admin edita sede y reemplaza horarios | ✅ Aprobada |
| Admin puede incluir inactivas con parametro | ✅ Aprobada |
| Admin reactiva sede | ✅ Aprobada |
| Cliente no puede incluir inactivas | ✅ Aprobada |
| Consulta publica solo muestra sedes activas | ✅ Aprobada |
| Detalle de sede inactiva solo visible para admin | ✅ Aprobada |
| Detalle publico de sede activa | ✅ Aprobada |
| Editar con horarios traslapados no modifica nada | ✅ Aprobada |
| Editar sin horarios conserva los actuales | ✅ Aprobada |
| No admin recibe 403 en escritura | ✅ Aprobada |
| Reactivar sede exige admin y sede existente | ✅ Aprobada |
| Rechaza dia semana fuera de rango | ✅ Aprobada |
| Rechaza hora cierre menor o igual a apertura | ✅ Aprobada |
| Rechaza horarios traslapados en el mismo dia | ✅ Aprobada |
| Sin token recibe 401 en escritura | ✅ Aprobada |

### Feriado

| Caso de prueba | Resultado |
|---|---|
| Cotizar avisa el feriado | ✅ Aprobada |
| Crud y permisos | ✅ Aprobada |
| Feriado de otro dia no bloquea | ✅ Aprobada |
| Feriado de todas las sedes bloquea pedidos | ✅ Aprobada |
| Feriado de una sede no cierra las demas | ✅ Aprobada |
| No usa sedes de otro negocio | ✅ Aprobada |

## Módulo `menu`

### Menu Gestion

| Caso de prueba | Resultado |
|---|---|
| Actualizar grupo reemplaza sus opciones | ✅ Aprobada |
| Admin y operador pueden crear categoria | ✅ Aprobada |
| Clientes y repartidores no pueden escribir menu | ✅ Aprobada |
| Consulta publica de opciones y producto | ✅ Aprobada |
| Crea grupos anidados tamano adicion y excluible | ✅ Aprobada |
| Delete producto hace borrado logico | ✅ Aprobada |
| Detalle categoria inactiva solo visible para gestores | ✅ Aprobada |
| Detalle producto no disponible solo visible para gestores | ✅ Aprobada |
| Lista categorias solo incluye activas | ✅ Aprobada |
| Lista productos solo incluye disponibles | ✅ Aprobada |
| Operador actualiza producto | ✅ Aprobada |
| Operador actualiza y desactiva categoria | ✅ Aprobada |
| Operador crea producto valido | ✅ Aprobada |
| Rechaza precio negativo o tiempo invalido | ✅ Aprobada |
| Sin token da 401 en escritura | ✅ Aprobada |

### Producto Disponibilidad

| Caso de prueba | Resultado |
|---|---|
| Gestor reactiva producto con patch | ✅ Aprobada |
| Put sin disponible no lo cambia | ✅ Aprobada |
| Solo gestores listan productos no disponibles | ✅ Aprobada |

### Combo Gestion

| Caso de prueba | Resultado |
|---|---|
| Admin y operador crean combo con multiples productos | ✅ Aprobada |
| Clientes repartidores y anonimos no crean combos | ✅ Aprobada |
| Delete combo hace borrado logico | ✅ Aprobada |
| Detalle combo no disponible solo visible para gestores | ✅ Aprobada |
| Lista combos solo incluye disponibles | ✅ Aprobada |
| Operador actualiza combo y reemplaza componentes | ✅ Aprobada |
| Rechaza cantidad invalida en componente | ✅ Aprobada |
| Rechaza combo sin productos | ✅ Aprobada |
| Rechaza producto inexistente o repetido | ✅ Aprobada |
| Rechaza que un combo se incluya a si mismo | ✅ Aprobada |

### Catalogo Sede

| Caso de prueba | Resultado |
|---|---|
| Catalogo de sede inactiva o inexistente responde 404 | ✅ Aprobada |
| Catalogo no marca agotado si no controla stock | ✅ Aprobada |
| Catalogo publico filtra por sede y marca agotados | ✅ Aprobada |

## Módulo `inventario`

### Inventario Sede

| Caso de prueba | Resultado |
|---|---|
| Actualiza disponibilidad por patch | ✅ Aprobada |
| Admin tambien puede gestionar inventario | ✅ Aprobada |
| Cliente no puede modificar inventario | ✅ Aprobada |
| Elimina inventario de un producto | ✅ Aprobada |
| Genera alerta stock bajo al guardar stock igual o menor | ✅ Aprobada |
| Lista inventario filtrado por sede | ✅ Aprobada |
| No genera alerta si stock es superior o no controla stock | ✅ Aprobada |
| Operador asigna y actualiza inventario | ✅ Aprobada |
| Operador no asignado recibe 403 en todos los metodos | ✅ Aprobada |
| Rechaza sede inactiva producto no disponible y stock invalido | ✅ Aprobada |

## Módulo `cobertura`

### Zonas Api

| Caso de prueba | Resultado |
|---|---|
| Admin crea zona por radio y por poligono | ✅ Aprobada |
| Admin de otro negocio no ve la sede | ✅ Aprobada |
| Editar cambia de radio a poligono y borrar desactiva | ✅ Aprobada |
| Geometria incompleta da 400 | ✅ Aprobada |
| Operador consulta pero no crea | ✅ Aprobada |
| Verificar cobertura es publico | ✅ Aprobada |
| Zona inactiva o sede inactiva no cubren | ✅ Aprobada |

### Capacidad Franjas

| Caso de prueba | Resultado |
|---|---|
| Editar tope y no superar el general | ✅ Aprobada |
| Eliminar es logico y permite volver a crearla | ✅ Aprobada |
| Franja de las 23 termina al final del dia | ✅ Aprobada |
| La hora de inicio debe ser en punto | ✅ Aprobada |
| Listar devuelve tope general y franjas ordenadas | ✅ Aprobada |
| Listar incluye la ocupacion de la franja de hoy | ✅ Aprobada |
| No se repite la misma franja | ✅ Aprobada |
| Operador define franja de una hora | ✅ Aprobada |
| Operador solo maneja su sede y el cliente nada | ✅ Aprobada |
| Otro operador no edita franja ajena | ✅ Aprobada |
| Sin tope general no se puede definir franja | ✅ Aprobada |
| Solo recibido y en preparacion cuentan para el tope | ✅ Aprobada |
| Tope debe estar entre 1 y el tope general | ✅ Aprobada |

### Geometria

| Caso de prueba | Resultado |
|---|---|
| Distancia haversine | ✅ Aprobada |
| Poligono concavo | ✅ Aprobada |
| Poligono necesita tres puntos distintos | ✅ Aprobada |
| Punto dentro fuera y en el borde del poligono | ✅ Aprobada |

## Módulo `pedidos`

### Busqueda Pedidos Admin

| Caso de prueba | Resultado |
|---|---|
| Admin de otro negocio solo ve los suyos | ✅ Aprobada |
| Combinados fecha sede estado repartidor y zona | ✅ Aprobada |
| Combinados sin resultados | ✅ Aprobada |
| Desde posterior a hasta es error | ✅ Aprobada |
| El rango incluye ambos extremos | ✅ Aprobada |
| Estado invalido es error | ✅ Aprobada |
| Fecha exacta sigue funcionando | ✅ Aprobada |
| Identificadores mal formados son error | ✅ Aprobada |
| La respuesta trae datos legibles | ✅ Aprobada |
| Las consultas no crecen con el numero de pedidos | ✅ Aprobada |
| Las fechas usan el dia local | ✅ Aprobada |
| No encuentra por numero un pedido ajeno | ✅ Aprobada |
| Numero combinado con filtros que no cumple | ✅ Aprobada |
| Numero inexistente no trae nada | ✅ Aprobada |
| Numero no numerico es error | ✅ Aprobada |
| Parametros vacios se ignoran | ✅ Aprobada |
| Por estado uno o varios sin importar mayusculas | ✅ Aprobada |
| Por numero de pedido | ✅ Aprobada |
| Por rango de fechas | ✅ Aprobada |
| Por repartidor | ✅ Aprobada |
| Por sede | ✅ Aprobada |
| Por zona | ✅ Aprobada |
| Repartidor de otro negocio es error | ✅ Aprobada |
| Sede de otro negocio es prohibida | ✅ Aprobada |
| Sin filtros ve todos los de su negocio | ✅ Aprobada |
| Vacios mezclados con filtros llenos | ✅ Aprobada |
| Zona de otro negocio es error | ✅ Aprobada |

### Detalle Pedido Admin

| Caso de prueba | Resultado |
|---|---|
| Admin de otro negocio no lo ve | ✅ Aprobada |
| El cliente ve solo el suyo | ✅ Aprobada |
| Incluye productos direccion historial y motivo | ✅ Aprobada |

### Opciones Busqueda

| Caso de prueba | Resultado |
|---|---|
| El cliente no accede | ✅ Aprobada |
| Incluye zonas y repartidores inactivos | ✅ Aprobada |
| Solo sedes zonas y repartidores del negocio | ✅ Aprobada |

### Pedido Inventario

| Caso de prueba | Resultado |
|---|---|
| Cliente autenticado puede crear pedido | ✅ Aprobada |
| Descuento hasta el minimo genera alerta de stock bajo | ✅ Aprobada |
| Pedido con combo descuenta todos sus componentes | ✅ Aprobada |
| Pedido simple descuenta stock de la sede | ✅ Aprobada |
| Producto sin control de stock no se descuenta | ✅ Aprobada |
| Stock insuficiente devuelve 400 y revierte todo | ✅ Aprobada |

### Pedido Operacion

| Caso de prueba | Resultado |
|---|---|
| Admin cambia estado de cualquier sede | ✅ Aprobada |
| Admin ve todas las sedes y puede filtrar | ✅ Aprobada |
| Cantidad maxima por linea es 10 | ✅ Aprobada |
| Cliente filtra sus pedidos por sede sin trabajar en ella | ✅ Aprobada |
| Cliente id debe ser un cliente activo | ✅ Aprobada |
| Cliente no avanza el estado de su propio pedido | ✅ Aprobada |
| Cliente no cambia estado y pedido inexistente da 404 | ✅ Aprobada |
| Cliente no compra a nombre de otro ni fija descuento | ✅ Aprobada |
| Cliente solo lista sus pedidos | ✅ Aprobada |
| El producto debe venderse en la sede | ✅ Aprobada |
| Estado invalido en filtro da 400 | ✅ Aprobada |
| Filtra por fecha | ✅ Aprobada |
| Filtra por uno o varios estados | ✅ Aprobada |
| Flujo domicilio pasa por en camino | ✅ Aprobada |
| Flujo recoger termina en entregado | ✅ Aprobada |
| Ingrediente excluible se guarda como sin | ✅ Aprobada |
| Listar pedidos exige sesion | ✅ Aprobada |
| Operador crea pedido a nombre de cliente | ✅ Aprobada |
| Operador no crea pedido en sede ajena | ✅ Aprobada |
| Pedido con opciones suma su precio | ✅ Aprobada |
| Pedido para recoger no pasa a en camino | ✅ Aprobada |
| Personal de otra sede no cambia estado | ✅ Aprobada |
| Personal no filtra por sede ajena | ✅ Aprobada |
| Personal solo ve pedidos de sus sedes | ✅ Aprobada |
| Stock se descuenta al crear y no al cambiar estado | ✅ Aprobada |
| Transicion invalida no cambia nada | ✅ Aprobada |

### Pedido Repartidor

| Caso de prueba | Resultado |
|---|---|
| Flujo de entrega asigna el pedido y termina en entregado | ✅ Aprobada |
| No salta de listo a entregado | ✅ Aprobada |
| No toca pedidos fuera de su alcance | ✅ Aprobada |
| Pedido tomado desaparece para otro repartidor | ✅ Aprobada |
| Repartidor no crea pedidos | ✅ Aprobada |
| Servicio rechaza pedido tomado por otro durante la carrera | ✅ Aprobada |
| Sin sede asignada no ve pedidos | ✅ Aprobada |
| Solo ve domicilios despachables de sus sedes | ✅ Aprobada |

### Cobertura Pedido

| Caso de prueba | Resultado |
|---|---|
| Cobertura por poligono | ✅ Aprobada |
| Direccion fuera de cobertura se rechaza | ✅ Aprobada |
| Domicilio calcula tarifa y asigna la zona | ✅ Aprobada |
| El cliente no fija el costo de domicilio | ✅ Aprobada |
| Pedido minimo indica cuanto falta | ✅ Aprobada |
| Recoger en sede no exige cobertura ni minimo | ✅ Aprobada |
| Sede cerrada no recibe pedidos | ✅ Aprobada |
| Sede fuera de su horario del dia | ✅ Aprobada |
| Zona inactiva deja la direccion sin cobertura | ✅ Aprobada |

### Promocion Pedido

| Caso de prueba | Resultado |
|---|---|
| Aplica porcentaje por codigo sin distinguir mayusculas | ✅ Aprobada |
| Cotizar muestra el desglose sin crear el pedido | ✅ Aprobada |
| Cotizar reporta problemas sin fallar | ✅ Aprobada |
| Cupo de ayer no cuenta y cancelar libera cupo | ✅ Aprobada |
| Cupo diario se consume y se agota | ✅ Aprobada |
| Monto fijo por id | ✅ Aprobada |
| Monto minimo de la promocion | ✅ Aprobada |
| Productos aplicables | ✅ Aprobada |
| Promocion de otra sede no aplica | ✅ Aprobada |
| Vigencia y estado | ✅ Aprobada |

### Cancelacion Pedido

| Caso de prueba | Resultado |
|---|---|
| Cancelar combo devuelve sus componentes | ✅ Aprobada |
| Cancelar devuelve stock y queda en el historial | ✅ Aprobada |
| El personal no usa la cancelacion del cliente | ✅ Aprobada |
| No cancela dos veces ni pedidos ajenos | ✅ Aprobada |
| Solo se cancela en recibido | ✅ Aprobada |

### Rechazo Pedido

| Caso de prueba | Resultado |
|---|---|
| Aceptar lo pasa a cocina | ✅ Aprobada |
| Cocina cliente y operador ajeno no rechazan | ✅ Aprobada |
| Motivo obligatorio de al menos 10 caracteres | ✅ Aprobada |
| Rechazar combo devuelve sus componentes | ✅ Aprobada |
| Rechazar devuelve stock y el cliente ve el motivo | ✅ Aprobada |
| Solo pedidos entrantes | ✅ Aprobada |

### Capacidad Sede

| Caso de prueba | Resultado |
|---|---|
| Bloquea al llegar al tope con mensaje exacto | ✅ Aprobada |
| Cotizar avisa que no se puede confirmar | ✅ Aprobada |
| Franja inactiva no cuenta | ✅ Aprobada |
| La franja tiene prioridad sobre el tope general | ✅ Aprobada |
| No afecta a los pedidos ya confirmados | ✅ Aprobada |
| Por debajo del tope se permite | ✅ Aprobada |
| Reabre al bajar del tope | ✅ Aprobada |
| Reabre cuando el cliente cancela | ✅ Aprobada |
| Sin tope configurado se permite | ✅ Aprobada |
| Solo cuenta pedidos de la franja actual y de la sede | ✅ Aprobada |
| Tope general de la sede si no hay franja | ✅ Aprobada |
| Tope general invalido | ✅ Aprobada |

## Módulo `repartos`

### Asignacion Manual

| Caso de prueba | Resultado |
|---|---|
| Al entregar el repartidor vuelve a disponible | ✅ Aprobada |
| Asignar disponible lo marca ocupado | ✅ Aprobada |
| Lista repartidores de la sede con su estado | ✅ Aprobada |
| No asigna repartidor ocupado ni de otra sede | ✅ Aprobada |
| Otro operador o cocina no asignan | ✅ Aprobada |
| Reasignar libera al anterior | ✅ Aprobada |
| Repartidor que toma un pedido queda ocupado | ✅ Aprobada |
| Solo pedidos listos para despacho | ✅ Aprobada |

### Asignacion Automatica

| Caso de prueba | Resultado |
|---|---|
| Al liberarse un repartidor toma el pendiente | ✅ Aprobada |
| El interruptor reparte los que esperaban | ✅ Aprobada |
| Elige al disponible con menos pedidos del dia | ✅ Aprobada |
| Los cancelados no cuentan como carga | ✅ Aprobada |
| Recoger en sede no lleva repartidor | ✅ Aprobada |
| Sin disponibles queda pendiente con alerta | ✅ Aprobada |
| Sin la opcion activa no asigna | ✅ Aprobada |

## Módulo `promociones`

### Promocion

| Caso de prueba | Resultado |
|---|---|
| Admin gestiona promocion global | ✅ Aprobada |
| Admin y operador crean promocion porcentaje y monto | ✅ Aprobada |
| Clientes repartidores y anonimos no escriben promociones | ✅ Aprobada |
| Crea promocion con el payload del formulario | ✅ Aprobada |
| Crea promocion global sin codigo y sin productos | ✅ Aprobada |
| Cupo maximo diario es obligatorio | ✅ Aprobada |
| Delete promocion hace borrado logico | ✅ Aprobada |
| Detalle publico oculta inactiva o vencida | ✅ Aprobada |
| Gestion incluye inactivas con alcance por sede | ✅ Aprobada |
| Lista publica solo promociones activas y vigentes | ✅ Aprobada |
| Operador actualiza promocion y reemplaza productos | ✅ Aprobada |
| Operador no crea promocion global ni de sede ajena | ✅ Aprobada |
| Operador no edita ni desactiva promocion global o ajena | ✅ Aprobada |
| Operador no mueve su promocion a otra sede ni la vuelve global | ✅ Aprobada |
| Rechaza codigo duplicado | ✅ Aprobada |
| Rechaza descuento ambos o ninguno | ✅ Aprobada |
| Rechaza fechas invalidas | ✅ Aprobada |
| Rechaza porcentaje fuera de rango | ✅ Aprobada |
| Rechaza sede o producto inexistente | ✅ Aprobada |

## Módulo `notificaciones`

### Correos Por Evento

| Caso de prueba | Resultado |
|---|---|
| Cambio de estado desactivado | ✅ Aprobada |
| Cancelacion y asignacion desactivadas | ✅ Aprobada |
| Cliente sin correo real no recibe | ✅ Aprobada |
| Confirmacion desactivada | ✅ Aprobada |
| La configuracion es por negocio | ✅ Aprobada |
| Por defecto todos los eventos envian correo | ✅ Aprobada |
| Si el pedido falla no sale correo | ✅ Aprobada |

### Configuracion Correos Api

| Caso de prueba | Resultado |
|---|---|
| Solo el admin | ✅ Aprobada |
| Todos activos por defecto y se editan | ✅ Aprobada |

### Notificacion Cancelacion Operador

| Caso de prueba | Resultado |
|---|---|
| Admin ve las alertas de su negocio y filtra por sede | ✅ Aprobada |
| Cancelacion fallida no genera alerta | ✅ Aprobada |
| Cancelar crea alerta para la sede con numero y hora | ✅ Aprobada |
| El cancelado sale de entrantes y del tablero | ✅ Aprobada |
| El rechazo de la sede no genera alerta al operador | ✅ Aprobada |
| Los correos al cliente no aparecen en el panel | ✅ Aprobada |
| Marcar como leida | ✅ Aprobada |
| Marcar todas como leidas | ✅ Aprobada |
| No se marca la alerta de otra sede | ✅ Aprobada |
| Operador de otra sede no ve la alerta | ✅ Aprobada |
| Operador lista alertas de su sede | ✅ Aprobada |
| Solo personal de panel | ✅ Aprobada |

### Notificacion Repartidor Asignado

| Caso de prueba | Resultado |
|---|---|
| Asignacion automatica tambien avisa | ✅ Aprobada |
| Asignacion manual crea aviso con numero y direccion | ✅ Aprobada |
| El aviso no depende de los correos del cliente | ✅ Aprobada |
| El operador no ve el aviso del repartidor | ✅ Aprobada |
| Otro repartidor no ve el aviso | ✅ Aprobada |
| Pedido sin repartidor no genera aviso | ✅ Aprobada |
| Repartidor lista sus avisos no leidos | ✅ Aprobada |
| Repartidor marca su aviso como leido | ✅ Aprobada |
| Repartidor no marca el aviso de otro | ✅ Aprobada |
| Repartidor no ve alertas generales de la sede | ✅ Aprobada |

## Módulo `reportes`

### Reporte Ventas Sede Zona

| Caso de prueba | Resultado |
|---|---|
| Agrupa aparte los pedidos sin zona | ✅ Aprobada |
| El periodo incluye los dos dias limite y deja fuera el resto | ✅ Aprobada |
| Excluye pedidos cancelados | ✅ Aprobada |
| Exige fechas de inicio y fin | ✅ Aprobada |
| Lista sedes y zonas sin ventas con cero | ✅ Aprobada |
| No incluye datos de otro negocio | ✅ Aprobada |
| Rechaza inicio posterior al fin | ✅ Aprobada |
| Solo el admin puede generar el reporte | ✅ Aprobada |
| Suma pedidos y valor por sede y zona | ✅ Aprobada |

### Ocupacion Cocina

| Caso de prueba | Resultado |
|---|---|
| Marca alerta al llegar al porcentaje del negocio | ✅ Aprobada |
| Porcentaje es pedidos en curso sobre el tope | ✅ Aprobada |
| Sede sin tope no tiene porcentaje | ✅ Aprobada |
| Solo cuentan los pedidos recibidos o en preparacion | ✅ Aprobada |
| Solo el admin puede verla | ✅ Aprobada |
| Una fila por sede activa del negocio | ✅ Aprobada |
| Usa el tope de la franja actual | ✅ Aprobada |

## Módulo `core`

### Permisos Por Rol

| Caso de prueba | Resultado |
|---|---|
| Cambio de rol en bd aplica aunque el token siga anterior | ✅ Aprobada |
| Combinacion de roles con or | ✅ Aprobada |
| Matriz de acceso por rol | ✅ Aprobada |
| Permiso rechaza usuario inactivo | ✅ Aprobada |
| Sin token da 401 | ✅ Aprobada |
| Usuario inactivo con token emitido no accede | ✅ Aprobada |

### Documentacion Api

| Caso de prueba | Resultado |
|---|---|
| El esquema openapi incluye los endpoints y la seguridad jwt | ✅ Aprobada |
| Swagger ui y redoc cargan sin iniciar sesion | ✅ Aprobada |
