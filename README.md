# RecetaYa - Microservicio de Inventario

Microservicio responsable de medicamentos, sucursales y existencias.

## Funcionalidades

- CRUD de medicamentos y sucursales.
- Administración de stock disponible y reservado.
- Reserva de medicamentos por receta.
- Descuento de unidades reservadas al confirmar una dispensación.
- Reposición de existencias.
- Registro en Eureka.

## Endpoints

| Método | Ruta |
|---|---|
| GET, POST | /medicamentos |
| GET, PUT, DELETE | /medicamentos/{id} |
| GET, POST | /sucursales |
| GET, PUT, DELETE | /sucursales/{id} |
| GET, POST | /inventario/stock |
| GET, PUT, DELETE | /inventario/stock/{id} |
| GET | /inventario/sucursal/{id} |
| POST | /inventario/reservas |
| POST | /inventario/dispensaciones |
| POST | /inventario/dispensaciones/lote |
| POST | /inventario/reposiciones |
| POST | /interno/inventario/reservas |
| POST | /interno/inventario/dispensaciones |

## Configuración

- Puerto: 8083.
- Base de datos local: H2.
- Perfil docker: MySQL, base de datos inventariodb.

## Pruebas locales

Se registraron 100 unidades de un medicamento.

La reserva manual de cinco unidades dejó 95 disponibles y cinco reservadas.

Después de confirmar la dispensación quedaron 95 disponibles y cero reservadas.

## Compilación

```bash
bash mvnw clean package
docker build -t recetaya-inventario:ev3 .
```

Verificacion AWS
EtapaDisponibleReservado
Inicial1000
Reserva mediante Lambda955
Dispensacion confirmada950

Resultados obtenidos en EC2 con MySQL y Amazon SQS.
