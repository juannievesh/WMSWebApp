# Diseño del experimento de confidencialidad (ASR2)

## Contenido
1. [Especificación del experimento](#especificación-del-experimento)  
2. [Elementos de arquitectura](#elementos-de-arquitectura)  
3. [Estilos de arquitectura](#estilos-de-arquitectura)  
4. [Tácticas y patrones de arquitectura](#tácticas-y-patrones-de-arquitectura)  
5. [Tecnologías y argumentación](#tecnologías-y-argumentación)  

---

## Especificación del experimento

| Campo | Descripción |
|--------|-------------|
| **Título del experimento** | Evaluación de confidencialidad ante ataques de spoofing a RDS |
| **ASRs involucrados** | **ASR2 – Confidencialidad ante ataque de spoofing a RDS**<br><br>Como desarrollador del sistema, dado que el entorno distribuido se encuentra bajo un ataque activo de spoofing orientado a la base de datos RDS, en el cual actores externos intentan suplantar componentes de lógica enviando credenciales falsas o comprometidas, quiero que el sistema detecte y bloquee en tiempo real dichas solicitudes, registre el evento de seguridad y evite cualquier acceso no autorizado a la información almacenada, con el fin de garantizar la confidencialidad de los datos en RDS, incluyendo órdenes, inventarios y datos de clientes. El sistema deberá bloquear al menos el 99% de los intentos de conexión no autorizados hacia la base de datos. |
| **Propósito del experimento** | Validar si el sistema puede detectar y bloquear en tiempo real ataques de spoofing contra RDS, manteniendo una tasa de bloqueo ≥99% y registrando todos los eventos de seguridad para proteger datos confidenciales (órdenes, inventarios y datos de clientes). |
| **Resultados esperados** | - Tasa de bloqueo ≥99% de conexiones no autorizadas.<br>- Detección en tiempo real (latencia < 1 segundo).<br>- Registro completo de eventos de seguridad.<br>- Cero falsos positivos para conexiones legítimas.<br>- Protección total de datos confidenciales. |
| **Infraestructura computacional requerida** | - **1 instancia EC2 con componente de lógica** (`logic-instance`).<br>- **1 RDS PostgreSQL** (`DataBaseWMS`) con RDS Proxy y parameter group personalizado.<br>- **1 instancia EC2 simulando atacante** (`attacker-instance`).<br>- **CloudWatch Logs, Metric Filters y SNS** para detección y alertas en tiempo real. |
| **Descripción del experimento** | Se emulan ataques de spoofing donde un actor externo intenta conectarse a RDS usando credenciales falsas o comprometidas. El experimento mide la tasa de bloqueo, el tiempo de detección, el registro de eventos y la ausencia de falsos positivos. Se ensayan dos escenarios: (1) credenciales inexistentes o contraseñas incorrectas y (2) credenciales válidas sin autorización sobre el Proxy/IAM. |
| **Plan de uso de IAG** | IAG se utiliza para generar scripts de ataque automatizados, analizar los logs de CloudWatch, sintetizar métricas de monitoreo y redactar el análisis del experimento. |

---

## Elementos de arquitectura

### Diagrama de componentes

El flujo experimental se compone de:

- **Componente de Lógica (Cliente legítimo):** servicio autorizado que accede a la base mediante RDS Proxy e IAM DB Authentication.  
- **RDS Proxy + RDS PostgreSQL:** expone la base con controles de identidad, logging (`log_connections`, `pgaudit`) y envío a CloudWatch.  
- **Actor Atacante:** scripts en EC2 que generan intentos no autorizados (credenciales falsas o válidas sin permisos).  
- **Canal de Monitoreo:** CloudWatch + métricas + SNS para alertar y permitir la correlación con los intentos detectados.  

![Diagrama de componentes - Experimento de Confidencialidad](/.attachments/confidencialidad-componentes.png)

---

### Diagrama de despliegue  

#### a. Específico del experimento
- **logic-instance:** EC2 en subred privada con rol IAM que permite autenticación a través de RDS Proxy.  
- **rds-proxy:** gestiona credenciales IAM y oculta la base de datos, con políticas de acceso explícitas.  
- **database-instance:** RDS PostgreSQL con parameter group de auditoría y envío de logs a CloudWatch.  
- **attacker-instance:** EC2 en subred/SG no autorizada que ejecuta `attacker.py` para validar el bloqueo.  
- **Cliente de monitoreo (CloudWatch/SNS):** genera métricas y notificaciones de seguridad usando filtros sobre los logs (`FATAL: password authentication failed`, `no pg_hba.conf entry`).  

![Diagrama de despliegue - Experimento de Confidencialidad](/.attachments/confidencialidad-despliegue.png)

#### b. Global
Escenario extendido con múltiples servicios de lógica detrás de un balanceador y estrategias adicionales: rotación automática de secretos, firewall a nivel WAF, integración con SIEM y orquestadores de respuesta.

![Diagrama global - Experimento de Confidencialidad](/.attachments/confidencialidad-global.png)

---

## Estilos de arquitectura

| Estilo | Argumentación | Beneficios y desventajas (ASRs) |
|--------|---------------|----------------------------------|
| **Cliente/Servidor (Database)** | RDS actúa como servidor centralizado que autentica clientes vía Proxy/IAM y registra toda actividad. | **+** Control centralizado y trazabilidad.<br>**+** Auditoría integrada.<br>**-** Requiere endurecer RDS como punto crítico. |
| **Microservicios distribuidos** | Servicios de lógica desacoplados consumen la base mediante interfaces seguras y roles específicos. | **+** Aislamiento de fallos y responsabilidades.<br>**+** Escalado independiente.<br>**-** Mayor complejidad para gestionar permisos y secretos. |
| **Arquitectura de seguridad en capas** | Defensa en profundidad usando VPC, SG, IAM, Proxy, auditoría y monitoreo activo. | **+** Reduce superficie de ataque.<br>**+** Permite detección temprana.<br>**-** Incrementa esfuerzo operativo y de configuración. |

---

## Tácticas y patrones de arquitectura

| Táctica/Patrón | Descripción | Beneficios y desventajas (ASRs) |
|----------------|-------------|----------------------------------|
| **Autenticación y autorización en múltiples capas** | IAM DB Authentication + RDS Proxy + roles mínimos en PostgreSQL. | **+** Dificulta spoofing con credenciales filtradas.<br>**-** Requiere sincronización entre IAM y RDS. |
| **Auditoría y logging enriquecido** | Parameter group con `log_connections`, `pgaudit.log=all`, `log_line_prefix` con metadata. | **+** Evidencia detallada para análisis forense.<br>**-** Incrementa volumen de logs. |
| **Control de acceso en red** | Security Groups y subredes privadas, denegando cualquier origen no autorizado. | **+** Bloqueos tempranos antes de llegar a la base.<br>**-** Necesita mantenimiento al cambiar infraestructura. |
| **Detección y respuesta automatizada** | CloudWatch Metric Filters + Alarma → SNS → correo/Slack. | **+** Alertas en <1s.<br>**-** Depende de calidad de filtros/umbral. |
| **Rotación de secretos** | Secrets Manager con rotación automática para RDS Proxy. | **+** Minimiza exposición de credenciales estáticas.<br>**-** Implica procesos adicionales de DevOps. |

---

## Tecnologías y argumentación

| Tecnología | Descripción |
|-------------|-------------|
| **Amazon RDS PostgreSQL + RDS Proxy** | Base relacional gestionada con proxy que centraliza credenciales IAM, reduce exposición y mejora auditoría. |
| **AWS IAM y Secrets Manager** | Gestionan identidades y secretos de forma centralizada, habilitando autenticación temporal. |
| **CloudWatch Logs, Metrics y SNS** | Capturan eventos de seguridad, generan métricas en tiempo real y notifican al equipo. |
| **Python (psycopg2) + Bash** | Scripts de ataque (`attacker.py`) y orquestación (`runner.sh`) para automatizar las pruebas. |
| **AWS Console / AWS CLI** | Permiten aprovisionar manualmente RDS, Proxy, Security Groups y alarmas. |
| **Terraform (infra opcional)** | Plantilla en `experiments/asr2-confidencialidad/infra/terraform` que automatiza todo el laboratorio. |

---
