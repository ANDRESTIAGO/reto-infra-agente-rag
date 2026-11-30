# Evaluación de la recuperación (hits@k)

Conjunto congelado: `eval/questions.json` (tag `eval-freeze-v1`). **k declarado = 4.**
Acierto: algún fragmento de los k primeros es del documento esperado y de la página/sección esperada.

## Resultado oficial: hits@4 = **19/20** (95%)

Complemento: hits@1 = 10/20 · hits@3 = 18/20 · hits@5 = 19/20

| Id | Pregunta | Fuente esperada | Posición del primer acierto | Acierto @4 | Primer resultado (puntaje) |
|---|---|---|---|---|---|
| E01 | ¿Qué es la elasticidad rápida en la computación en la nube según NIST? | nist-sp800-145 p. 6 | 1 | ✅ | NIST SP 800-145 — The NIST Definition of Cloud Computing — p. 6 (0.828) |
| E02 | ¿En qué se diferencian una nube privada y una nube comunitaria según NIST? | nist-sp800-145 p. 7 | — | ❌ | NIST SP 800-207 — Zero Trust Architecture — p. 52 (0.818) |
| E03 | ¿Por qué Google no persigue una disponibilidad del 100 % en sus servicios? | sre-ch03 § Embracing Risk | 2 | ✅ | Google SRE Book — Cap. 3: Embracing Risk — § Measuring Service Risk (0.831) |
| E04 | ¿Cómo calcula Google la disponibilidad agregada de un servicio a partir de las solicitudes? | sre-ch03 § Measuring Service Risk | 1 | ✅ | Google SRE Book — Cap. 3: Embracing Risk — § Measuring Service Risk (0.844) |
| E05 | ¿Cómo se distingue un SLA de un SLO? | sre-ch04 § Agreements | 2 | ✅ | Google SRE Book — Cap. 4: Service Level Objectives — § Service Level Objectives > Service Level Terminology (0.838) |
| E06 | ¿Qué diferencia hay entre el monitoreo de caja negra y el de caja blanca? | sre-ch06 § Black-Box Versus White-Box / Definitions | 1 | ✅ | Google SRE Book — Cap. 6: Monitoring Distributed Systems — § Black-Box Versus White-Box (0.804) |
| E07 | ¿Qué problemas presenta el balanceo de carga basado en DNS? | sre-ch19 § Load Balancing Using DNS | 1 | ✅ | Google SRE Book — Cap. 19: Load Balancing at the Frontend — § Load Balancing Using DNS (0.835) |
| E08 | ¿Qué es el estado lame duck de un backend y para qué sirve? | sre-ch20 § Lame Duck State | 1 | ✅ | Google SRE Book — Cap. 20: Load Balancing in the Datacenter — § Identifying Bad Tasks: Flow Control and Lame Ducks > A Robust Approach to Unhealthy Tasks: Lame Duck State (0.874) |
| E09 | ¿Qué diferencias hay entre un sitio alterno frío, uno tibio y uno caliente? | nist-sp800-34r1 p. 36, 61 | 2 | ✅ | OpenTelemetry — Observability primer — § Observability primer > Feedback (0.796) |
| E10 | ¿Qué es el tiempo máximo tolerable de inactividad (MTD) en un plan de contingencia? | nist-sp800-34r1 p. 31 | 1 | ✅ | NIST SP 800-34 Rev. 1 — Contingency Planning Guide for Federal Information Systems — p. 31 (0.850) |
| E11 | ¿Cuáles son los principios básicos de una arquitectura Zero Trust según NIST? | nist-sp800-207 p. 15, 16 | 4 | ✅ | NIST SP 800-207 — Zero Trust Architecture — p. 13 (0.877) |
| E12 | ¿Qué longitud mínima de contraseña exige la guía NIST SP 800-63B-4? | nist-sp800-63b-4 p. 25 | 1 | ✅ | NIST SP 800-63B-4 — Digital Identity Guidelines: Authentication and Authenticator Management — p. 25 (impresa 14) (0.856) |
| E13 | ¿Qué son los datos 0-RTT en TLS 1.3 y qué riesgos de seguridad tienen? | rfc8446 p. 17, 18, 19 | 1 | ✅ | RFC 8446 — The Transport Layer Security (TLS) Protocol Version 1.3 — p. 19, § 3.1. Basic Block Size (0.858) |
| E14 | ¿Cómo funciona un reloj de Lamport? | kleppmann-distsys p. 35, 36 | 1 | ✅ | M. Kleppmann — Distributed Systems, lecture notes (University of Cambridge, 2021/22) — p. 36 (0.814) |
| E15 | ¿Qué diferencia hay entre los modelos de sistema síncrono, parcialmente síncrono y asíncrono? | kleppmann-distsys p. 19, 20 | 2 | ✅ | M. Kleppmann — Distributed Systems, lecture notes (University of Cambridge, 2021/22) — p. 58 (0.829) |
| E16 | ¿Qué es una operación idempotente y por qué importa al reintentar solicitudes? | kleppmann-distsys p. 48 | 1 | ✅ | M. Kleppmann — Distributed Systems, lecture notes (University of Cambridge, 2021/22) — p. 48 (0.829) |
| E17 | ¿Cuáles son las falacias de la computación distribuida? | wiki-fallacies § The fallacies / History | 3 | ✅ | Wikipedia — Fallacies of distributed computing — § Introducción (0.875) |
| E18 | ¿Qué secciones propone Michael Nygard para documentar una decisión de arquitectura? | nygard-adr § Decision | 2 | ✅ | M. Nygard — Documenting Architecture Decisions (2011) — § More Reading (0.787) |
| E19 | ¿Qué es un span en el trazado distribuido? | otel-primer § Spans | 2 | ✅ | OpenTelemetry — Observability primer — § Understanding distributed tracing > Distributed traces (0.851) |
| E20 | ¿Qué tipo de acciones se realizan en la fase Optimize de FinOps? | finops-phases § Optimize | 2 | ✅ | FinOps Foundation — FinOps Phases — § Operate > Continuous Improvement & Usage (0.892) |
