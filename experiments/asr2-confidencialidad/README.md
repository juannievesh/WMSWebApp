# Experimento ASR2 – Confidencialidad ante ataques de spoofing a RDS

## Especificación del experimento
- **Título**: Evaluación de confidencialidad ante ataques de spoofing a RDS  
- **ASR**: ASR2 – Confidencialidad ante ataque de spoofing a RDS  
- **Historia**: Como desarrollador del sistema, dado que el entorno distribuido se encuentra bajo un ataque activo de spoofing orientado a la base de datos RDS, en el cual actores externos intentan suplantar componentes de lógica enviando credenciales falsas o comprometidas, quiero que el sistema detecte y bloquee en tiempo real dichas solicitudes, registre el evento de seguridad y evite cualquier acceso no autorizado a la información almacenada, con el fin de garantizar la confidencialidad de los datos en RDS, incluyendo órdenes, inventarios y datos de clientes. El sistema deberá bloquear al menos el 99% de los intentos de conexión no autorizados hacia la base de datos.  
- **Propósito**: Validar si el sistema puede detectar y bloquear en tiempo real ataques de spoofing contra RDS, manteniendo una tasa de bloqueo ≥99% y registrando todos los eventos de seguridad (órdenes, inventarios, clientes).  
- **Resultados esperados**:  
  - Tasa de bloqueo ≥99% de conexiones no autorizadas  
  - Detección en tiempo real (latencia < 1 segundo)  
  - Registro completo de eventos de seguridad  
  - Cero falsos positivos para conexiones legítimas  
  - Protección total de datos confidenciales  
- **Infraestructura**:  
  - 1 EC2 con lógica (cliente legítimo)  
  - 1 RDS PostgreSQL (DataBaseWMS)  
  - 1 EC2 atacante  

## Ajustes propuestos al diseño (mejoras)
- **IAM Database Authentication + RDS Proxy**: usar autenticación IAM para clientes legítimos y RDS Proxy con IAM; rechazar conexiones sin autenticación IAM desde subredes/SG no permitidas. Reduce exposición de credenciales estáticas.  
- **Parámetros de auditoría**: activar `log_connections=on`, `log_disconnections=on`, `log_line_prefix='%m [%p] user=%u db=%d app=%a client=%h'` y **pgaudit** (`pgaudit.log=all`, `pgaudit.log_parameter=on`) vía parameter group.  
- **Controles de red**: restringir por **Security Group** origen/puerto (5432) solo a `logic-instance` y `rds-proxy`; negar `attacker-instance`. Activar **RDS Enhanced Logging** a CloudWatch.  
- **Detección en tiempo real**: configurar **CloudWatch Metric Filters** sobre `FATAL: password authentication failed` y `no pg_hba.conf entry` y publicar a **SNS**.  
- **Rotación y secreto**: credenciales en **AWS Secrets Manager** con rotación; evitar variables de entorno planas en EC2.  
- **Rate limiting del atacante**: para medir latencia de detección < 1s, enviar ráfagas controladas y correlacionar timestamps de intento vs. evento en log.  

## Elementos de arquitectura
- **Componente de Lógica (cliente legítimo)**: accede a RDS mediante RDS Proxy con IAM.  
- **RDS PostgreSQL**: con parameter group de auditoría y logs a CloudWatch.  
- **Actor Atacante**: EC2 con scripts de conexión directa a RDS/Proxy con credenciales falsas o válidas pero sin autorización.  
- **Monitoreo**: CloudWatch Logs/Metrics, alarmas a SNS, y recolección local de métricas del experimento.  

## Estilos de arquitectura
- **Cliente/Servidor (Database)**: control centralizado de autenticación y auditoría en RDS.  
  - Beneficios: control y trazabilidad. Desventaja: punto focal del ataque.  
- **Microservicios distribuidos**: lógica independiente accediendo vía proxy seguro.  
  - Beneficios: aislamiento; desventaja: gestión de secretos más compleja.  
- **Seguridad en capas** (VPC, SG, IAM, Proxy, DB): defensa en profundidad.  
  - Beneficios: múltiples barreras; desventaja: mayor complejidad operativa.  

## Tácticas y patrones
- **Autenticación y Autorización**: IAM DB Auth + roles mínimos (principio de menor privilegio).  
- **Auditoría**: pgaudit y logs de conexión; correlación por `app_name` y `X-Request-ID`.  
- **Control de red**: listas de control por SG y subredes privadas.  
- **Detección y alerta**: filtros CloudWatch → métricas → alarmas SNS.  

## Métricas y metodología
- **Tasa de bloqueo (≥99%)**: `1 - (conn_permitidas_no_legitimas / intentos_no_legitimos)` calculado con resultados del script atacante más validación de que no hubo transacciones.  
- **Latencia de detección (<1s)**: `t_log_event - t_intento` usando timestamps sincronizados (NTP) y `log_line_prefix` con milisegundos.  
- **Registro completo**: presencia de eventos en CloudWatch con `user, db, client, app` y motivo del rechazo.  
- **Falsos positivos (0)**: ninguno de los intentos legítimos (cliente lógico vía Proxy) debe ser bloqueado.  

## Escenarios
1) **Credenciales falsas**: usuario inexistente o password inválido. Esperado: 100% bloqueos; eventos en <1s.  
2) **Credenciales válidas pero no autorizadas**: usuario válido sin permisos en `pg_hba`/IAM/rol. Esperado: 100% bloqueos; eventos en <1s.  

## Pasos del experimento
1) Desplegar RDS + Proxy + parameter group con auditoría; habilitar logs a CloudWatch.  
2) Configurar SGs: permitir 5432 solo desde `logic-instance` y `proxy`; negar `attacker-instance`.  
3) Configurar IAM DB Auth y secreto en Secrets Manager (cliente legítimo).  
4) Ejecutar `scripts/runner.sh` para lanzar ataques controlados (ambos escenarios).  
5) Recolectar:  
   - Salida de `scripts/attacker.py` (t_intento, resultado, error)  
   - Logs de RDS en CloudWatch (t_evento) y métricas/alarmas  
6) Analizar con `scripts/parse_logs.py`: bloqueo %, latencia, falsos positivos.  

## Aprovisionamiento sin Terraform
1. **Crear RDS PostgreSQL** desde la consola de AWS (subred privada, sin exposición pública).  
2. **Parameter group**: clonar el default y activar `log_connections`, `log_disconnections`, `log_line_prefix`, `pgaudit.log=all`, `pgaudit.log_parameter=on`. Asociarlo a la instancia.  
3. **RDS Proxy**: habilitar IAM DB Authentication y apuntarlo a la instancia. Definir target role y secreto en Secrets Manager (opcionalmente rotación automática).  
4. **Security Groups**:
   - `logic-sg`: permitir 5432 solo hacia el Proxy.
   - `attacker-sg`: sin reglas de salida permitidas hacia el Proxy/RDS.
5. **CloudWatch Logs & SNS**:
   - Activar envío de logs de RDS a CloudWatch.
   - Crear filtros de métrica (`password authentication failed`, `no pg_hba.conf entry`) y enlazar alarma SNS.
6. **Instancias EC2**:
   - `logic-instance`: lanzar en subred privada, asociar `logic-sg`, adjuntar rol IAM con permisos `rds-db:connect`.
   - `attacker-instance`: lanzar en subred/control que no tenga acceso al Proxy, asociar `attacker-sg`.
7. **Clonar repositorio** en cada instancia (mínimo en `attacker-instance`):
   ```bash
   sudo apt-get update -y && sudo apt-get install -y git python3 python3-pip
   git clone https://github.com/<tu-org>/WMSWebApp.git
   cd WMSWebApp/experiments/asr2-confidencialidad/scripts
   pip3 install -r ../../requirements.txt
   ```

## Aprovisionamiento con Terraform
- Directorio: `experiments/asr2-confidencialidad/infra/terraform/`
- Despliega RDS, RDS Proxy, Secrets Manager, Security Groups, EC2 (logic y attacker), CloudWatch (logs, métricas, alarmas) y SNS.
- Configura tus variables en `terraform.tfvars` (VPC, subredes, AMIs, correo opcional para alertas).
- Ejecución:
  ```bash
  cd experiments/asr2-confidencialidad/infra/terraform
  terraform init
  terraform plan -out=tfplan
  terraform apply tfplan
  ```
- Tras el `apply`, revisa los outputs (`db_proxy_endpoint`, `db_endpoint`, IDs de instancias). Las EC2 ya tendrán el repositorio en `/opt/WMSWebApp` y dependencias instaladas.
- Conecta a la `attacker-instance` (SSH o AWS SSM), exporta las variables del escenario y ejecuta `./runner.sh` como se detalla en la sección siguiente.

## Cómo ejecutar
- Requisitos en la instancia atacante: Python 3.11, `psycopg2-binary`, `jq` (opcional), acceso de red a RDS Proxy según el experimento.  
- Variables más comunes:
  - `DB_HOST`, `DB_PORT=5432`, `DB_NAME`, `DB_USER`, `DB_PASSWORD` (para ataques de password)  
  - `ATTEMPTS=200`, `CONCURRENCY=20`, `SCENARIO={fake_creds|valid_but_unauthorized}`, `APP_NAME=asr2-attacker`  

```bash
cd experiments/asr2-confidencialidad/scripts
chmod +x runner.sh
./runner.sh
```

## Evidencias
- CSV/JSON con resultados de intentos, métricas agregadas y gráficos sencillos (latencia, bloqueos).  
- Capturas de alarmas SNS (o IDs de eventos en CloudWatch) que corroboren detección en tiempo real.  

## Consideraciones de seguridad
- No reutilizar usuarios/productivos para pruebas.  
- Ejecutar el atacante desde una subred/SG bloqueada para verificar controles de red y mensajes `pg_hba`.  
- Rotar y destruir secretos/usuarios creados para el experimento.  


