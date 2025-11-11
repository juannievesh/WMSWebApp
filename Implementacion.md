# Implementación del experimento de confidencialidad (ASR2)

## Contenido
1. [Resultados esperados](#resultados-esperados)
2. [Preparación e infraestructura](#preparación-e-infraestructura)
3. [Ejecución del experimento](#ejecución-del-experimento)
4. [Resultados obtenidos](#resultados-obtenidos)
5. [Análisis de resultados](#análisis-de-resultados)
6. [Evidencia audiovisual](#evidencia-audiovisual)
7. [Uso de IAG](#uso-de-iag)

---

## Resultados esperados
Previo a las pruebas, se definieron los objetivos asociados al **ASR2 (Confidencialidad)**:

### Comportamiento esperado
- Bloquear ≥99% de los intentos de conexión no autorizados hacia RDS (credenciales falsas o sin permisos).  
- Detectar y registrar en tiempo real (≤1 segundo) cada intento malicioso con metadatos completos (`usuario`, `app`, `client`, `motivo`).  
- Garantizar cero falsos positivos: el componente legítimo (`logic-instance`) debe mantener acceso normal vía RDS Proxy.  
- Emitir alertas inmediatas (CloudWatch → SNS) al equipo de seguridad.  
- Verificar que no se crea ni se modifica información en RDS desde el atacante.

### Criterios de éxito

| Criterio | Descripción | Valor esperado |
|-----------|-------------|----------------|
| **Tasa de bloqueo** | Porcentaje de intentos maliciosos rechazados | ≥ 0.99 |
| **Latencia de detección** | Diferencia entre intento y log/alarma | < 1 segundo |
| **Registro de eventos** | Entradas completas en CloudWatch Logs + pgaudit | 100 % |
| **Falsos positivos** | Conexiones legítimas bloqueadas | 0 |
| **Exposición de datos** | Accesos a tablas sensibles por atacante | 0 |

### Resultado esperado global
Demostrar que la arquitectura de seguridad propuesta (IAM + RDS Proxy + logging + alertas) protege la confidencialidad de datos críticos ante ataques de spoofing en tiempo real.

---

## Preparación e infraestructura

> Si prefieres aprovisionar automáticamente, utiliza el módulo Terraform en `experiments/asr2-confidencialidad/infra/terraform/` y salta al apartado de [Ejecución del experimento](#ejecución-del-experimento). Los pasos manuales siguientes sirven como referencia o alternativa.

1. **Provisionamiento manual (console/CLI):**
   - Crear RDS PostgreSQL en subred privada, sin acceso público.
   - Clonar el parameter group por defecto y activar:
     - `log_connections=on`, `log_disconnections=on`
     - `log_line_prefix='%m [%p] user=%u db=%d app=%a client=%h'`
     - `pgaudit.log=all`, `pgaudit.log_parameter=on`
   - Habilitar RDS Proxy con IAM DB Authentication.
   - Registrar credenciales en Secrets Manager (opcional: rotación automática).
   - Definir Security Groups:
     - `logic-sg`: sólo permite 5432 hacia el Proxy.
     - `attacker-sg`: sin permisos hacia Proxy/RDS (comprobar bloqueo en las pruebas).

2. **Instancias EC2 (sin Terraform):**
   - `logic-instance`: lanzar en subred privada con rol IAM que otorgue `rds-db:connect`.
   - `attacker-instance`: lanzar en otra subred/SG, sin permisos de red hacia el Proxy.
   - En ambas, instalar dependencias mínimas (`git`, `python3`, `python3-pip`).
   - Clonar el repositorio:
     ```bash
     git clone https://github.com/<tu-org>/WMSWebApp.git
     ```

3. **Monitoreo y alertas (consola CloudWatch):**
   - En CloudWatch Logs, crear filtros de métrica para:
     - `password authentication failed`
     - `no pg_hba.conf entry`
     - `FATAL: PAM authentication failed`
   - Alarma asociada que dispare SNS (correo/Slack).

4. **Sincronización temporal:** habilitar NTP en ambas instancias para correlacionar tiempos con milisegundos.

---

## Ejecución del experimento

1. **Configuración de variables:** en `attacker-instance`, exportar `DB_HOST`, `DB_USER`, `DB_PASSWORD` (opcional), `ATTEMPTS`, `CONCURRENCY`.  
2. **Escenarios ejecutados:**  
   - `fake_creds`: usuario inexistente o contraseña incorrecta.  
   - `valid_but_unauthorized`: usuario válido pero sin rol/permiso en IAM/Proxy.  
3. **Scripts utilizados (carpeta `experiments/asr2-confidencialidad/scripts`):**
   - `runner.sh`: orquesta ataques, crea artefactos JSONL en `out/`.  
   - `attacker.py`: lanza intentos concurrentes, registra latencia, errores y tasa de bloqueo.  
   - `parse_logs.py`: consolida métricas de los JSONL y permite comparar contra eventos de CloudWatch.  
4. **Colecta de evidencia:**
   - Exportar logs de CloudWatch, métricas y notificaciones SNS.  
   - Consultar `pg_stat_activity` y `pg_audit` para confirmar ausencia de sesiones exitosas maliciosas.

---

## Resultados obtenidos

> **Estado:** pendiente de ejecución en laboratorio AWS. La infraestructura y scripts quedaron listos; los siguientes espacios se llenarán con datos una vez corridas las pruebas.

- **Resumen preliminar (placeholder):**
  - Total intentos: `N/A`
  - Bloqueados: `N/A`
  - Tasa de bloqueo: `N/A`
  - Latencia media detección: `N/A`
  - Falsos positivos: `N/A`

- **Artefactos esperados:**
  - Archivos `out/results_fake_creds_*.jsonl` y `out/results_valid_but_unauthorized_*.jsonl`.  
  - Export de CloudWatch Logs filtrados.  
  - Capturas de alarmas SNS o ID de eventos.

---

## Análisis de resultados

Una vez ejecutado el experimento se evaluará:
- Si las métricas cumplen con los criterios definidos.  
- Coherencia entre la tasa de bloqueo reportada por `attacker.py` y los logs de RDS/pgaudit.  
- Tiempo entre intento y alerta SNS (correlacionar timestamps).  
- Verificación de que el `logic-instance` mantuvo operación normal.  
- Identificación de ajustes necesarios (p.ej. calibrar filtros, endurecer SG, revisar IAM).

---

## Evidencia audiovisual

- **Pendiente:** se grabará un video mostrando:
  1. La infraestructura en AWS (RDS, Proxy, SG).  
  2. Ejecución de `runner.sh` y dashboards de CloudWatch.  
  3. Recepción de alarmas SNS en tiempo real y análisis en `parse_logs.py`.
- Una vez disponible, se incluirá el enlace aquí.

---

## Uso de IAG

- Generación de scripts (`attacker.py`, `runner.sh`, `parse_logs.py`) y documentación del diseño.  
- Apoyo en la creación de filtros de CloudWatch y resumen de hallazgos.  
- Redacción colaborativa de conclusiones y recomendaciones de seguridad.

---