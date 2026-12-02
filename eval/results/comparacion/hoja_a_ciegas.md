# Hoja de calificación a ciegas (C1 y C4)

Para cada pregunta hay dos respuestas, **X** e **Y**, en orden aleatorio. No abras `clave_NO_ABRIR.json` ni `respuestas.json` hasta terminar. Escribe 1 (cumple) o 0 (no cumple) en `calificacion_manual.csv`; donde dice `-`, el criterio no aplica.

- **C1 Estructura:** sigue la plantilla de su tipo (definición: definición breve + viñetas; comparación: una línea por concepto + «• Aspecto: A … / B …» + frase final; procedimiento: pasos numerados + frase final; cálculo: resultado primero, luego fórmula, datos y convenciones; saludo: ≤ 3 frases; fuera de dominio: rechazo cortés + ejemplo de pregunta válida).
- **C4 Fidelidad:** no afirma nada que no esté en los fragmentos mostrados; si no hay evidencia, lo declara.


---

## C01 · tipo decidido: definicion · ruta: RAG

**Pregunta:** ¿Qué es la elasticidad rápida en la computación en la nube según NIST?

<details><summary>Fragmentos entregados al modelo (para juzgar C4)</summary>

**[NIST SP 800-145, p. 6]**

> 2 2. The NIST Definition of Cloud Computing Cloud computing is a model for enabling ubiquitous, convenient, on-demand network access to a shared pool of configurable computing resources (e.g., networks, servers, storage, applications, and services) that can be rapidly provisioned and released with minimal management effort or service provider interaction. This cloud model is composed of five essential characteristics, three service models, and four deployment models. Essential Characteristics: On-demand self-service. A consumer can unilaterally provision computing capabilities, such as server time and network storage, as needed automatically without requiring human interaction with each service provider. Broad network access. Capabilities are available over the network and accessed through standard mechanisms that promote use by heterogeneous thin or thick client platforms (e.g., mobile phones, tablets, laptops, and workstations). Resource pooling. The provider’s computing resources are pooled to serve multiple consumers using a multi-tenant model, with different physical and virtual resources dynamically assigned and reassigned according to consumer demand. There is a sense of location independence in that the customer generally has no control or knowledge over the exact location of the provided resources but may be able to specify location at a higher level of abstraction (e.g., country, state, or datacenter). Examples of resources include storage, processing, memory, and network bandwidth. Rapid elasticity. Capabilities can be elastically provisioned and released, in some cases automatically, to scale rapidly outward and inward commensurate with demand. To the consumer, the capabilities available for provisioning often appear to be unlimited and can be appropriated in any quantity at any time. Measured service. Cloud systems automatically control and optimize resource use

**[RFC 8446, p. 155, § Appendix E. Overview of Security Properties]**

> Anil Gangolli anil@busybuddha.org David M. Garrett dave@nulldereference.com Illya Gerasymchuk Independent illya@iluxonchik.me Alessandro Ghedini Cloudflare Inc. alessandro@cloudflare.com Daniel Kahn Gillmor ACLU dkg@fifthhorseman.net Matthew Green Johns Hopkins University mgreen@cs.jhu.edu Jens Guballa ETAS jens.guballa@etas.com Felix Guenther TU Darmstadt mail@felixguenther.info Vipul Gupta (co-author of [RFC4492]) Sun Microsystems Laboratories vipul.gupta@sun.com Chris Hawk (co-author of [RFC4492]) Corriente Networks LLC chris@corriente.net Kipp Hickman Alfred Hoenes David Hopwood Independent Consultant david.hopwood@blueyonder.co.uk

**[NIST SP 800-207, p. 53]**

> NIST SP 800-207 ZERO TRUST ARCHITECTURE 44 This publication is available free of charge from: https://doi.org/10.6028/NIST.SP.800-207 [SP800-63] Grassi PA, Garcia ME, Fenton JL (2017) Digital Identity Guidelines. (National Institute of Standards and Technology, Gaithersburg, MD), NIST Special Publication (SP) 800-63-3, Includes updates as of March 2, 2020. https://doi.org/10.6028/NIST.SP.800-63-3 [SP800-63A] Grassi PA, Fenton JL, Lefkovitz NB, Danker JM, Choong Y-Y, Greene KK, Theofanos MF (2017) Digital Identity Guidelines: Enrollment and Identity Proofing. (National Institute of Standards and Technology, Gaithersburg, MD), NIST Special Publication (SP) 800-63A, Includes updates as of March 2, 2020. https://doi.org/10.6028/NIST.SP.800-63A [SP800-160v1] Ross R, McEvilley M, Oren JC (2016) Systems Security Engineering: Considerations for a Multidisciplinary Approach in the Engineering of Trustworthy Secure Systems. (National Institute of Standards and Technology, Gaithersburg, MD), NIST Special Publication (SP) 800-160, Vol. 1, Includes updates as of March 21, 2018. https://doi.org/10.6028/NIST.SP.800-160v1 [SP800-160v2] Ross R, Pillitteri V, Graubart R, Bodeau D, McQuaid R (2019) Developing Cyber Resilient Systems: A Systems Security Engineering Approach. (National Institute of Standards and Technology, Gaithersburg,

**[NIST SP 800-63B-4, p. 96 (impresa 85)]**

> https: //doi.org/10.6028/NIST.SP.800-90Ar1 [SP800-90B] Turan MS, Barker E, Kelsey J, McKay K, Baish M, Boyle M (2018) Recommendation for the Entropy Sources Used for Random Bit Generation. (National Institute of Standards and Technology, Gaithersburg, MD), NIST Special Publication (SP) NIST SP 800-90B. https://doi.org/10.6028/NIST.SP.800-90B [SP800-90C] Barker E, Kelsey J, McKay K, Roginsky A, Turan MS (2024) Recommendation for Random Bit Generator (RBG) Constructions. (National Institute of Standards and Technology, Gaithersburg, MD), Draft NIST Special Publication (SP) NIST SP 800-90C. https://doi.org/10.6028/NIST.SP.800-90C.4pd [SP800-131A] Barker E, Roginsky A (2019) Transitioning the Use of Cryptographic Algorithms and Key Lengths. (National Institute of Standards and Technology, Gaithersburg, MD), NIST Special Publication (SP) NIST SP 800-131Ar2. https://doi.org/ 10.6028/NIST.SP.800-131Ar2 [SP800-132] Turan M, Barker E, Burr W, Chen L (2010) Recommendation for Password- Based Key Derivation. (National Institute of Standards and Technology, Gaithersburg, MD), NIST Special Publication (SP) NIST SP 800-132. https://doi.org/10.6028/NIST.SP. 800-132 [SP800-157] Ferraiolo

</details>

### Respuesta X

La elasticidad rápida es la capacidad de aprovisionar y liberar recursos de forma elástica, en algunos casos automáticamente, para escalar rápidamente hacia afuera y hacia adentro según la demanda [NIST SP 800-145, p. 6].

• Escalado según demanda: los recursos se ajustan en proporción a la demanda del consumidor [NIST SP 800-145, p. 6].
• Automatización: el aprovisionamiento y la liberación pueden ser automáticos en algunos casos [NIST SP 800-145, p. 6].
• Apariencia de capacidad ilimitada: para el consumidor, las capacidades disponibles a menudo parecen ilimitadas y pueden tomarse en cualquier cantidad y en cualquier momento [NIST SP 800-145, p. 6].

### Respuesta Y

La elasticidad rápida es la capacidad de aprovisionar y liberar recursos de cómputo para escalar hacia arriba o hacia abajo según la demanda. [NIST SP 800-145, p. 6]

Elementos clave:
- Aprovisionamiento y liberación elásticos: las capacidades pueden aprovisionarse y liberarse de forma elástica, en algunos casos automáticamente. [NIST SP 800-145, p. 6]
- Escalado rápido según la demanda: el escalado se produce hacia afuera y hacia adentro de forma proporcional a la demanda. [NIST SP 800-145, p. 6]
- Apariencia de capacidad ilimitada: para el consumidor, las capacidades disponibles suelen parecer ilimitadas y pueden adquirirse en cualquier cantidad y en cualquier momento. [NIST SP 800-145, p. 6]


---

## C02 · tipo decidido: definicion · ruta: RAG

**Pregunta:** ¿Cuáles son los principios básicos de una arquitectura Zero Trust según NIST?

<details><summary>Fragmentos entregados al modelo (para juzgar C4)</summary>

**[NIST SP 800-207, p. 13]**

> NIST SP 800-207 ZERO TRUST ARCHITECTURE 4 This publication is available free of charge from: https://doi.org/10.6028/NIST.SP.800-207 2 Zero Trust Basics Zero trust is a cybersecurity paradigm focused on resource protection and the premise that trust is never granted implicitly but must be continually evaluated. Zero trust architecture is an end-to- end approach to enterprise resource and data security that encompasses identity (person and non- person entities), credentials, access management, operations, endpoints, hosting environments, and the interconnecting infrastructure. The initial focus should be on restricting resources to those with a need to access and grant only the minimum privileges (e.g., read, write, delete) needed to perform the mission. Traditionally, agencies (and enterprise networks in general) have focused on perimeter defense and authenticated subjects are given authorized access to a broad collection of resources once on the internal network. As a result, unauthorized lateral movement within the environment has been one of the biggest challenges for federal agencies. The Trusted Internet Connections (TIC) and agency perimeter firewalls provide strong internet gateways. This helps block attackers from the internet, but the TICs and perimeter firewalls are less useful for detecting and blocking attacks from inside the network and cannot protect subjects outside of the enterprise perimeter (e.g., remote workers, cloud-based services, edge devices, etc.). An operative definition of zero trust and zero trust architecture is as follows: Zero trust (ZT) provides a collection of concepts and ideas designed to minimize uncertainty in enforcing accurate, least privilege per-request access decisions in information systems and services in the face of a network viewed as compromised.

**[NIST SP 800-207, p. 4]**

> NIST SP 800-207 ZERO TRUST ARCHITECTURE ii This publication is available free of charge from: https://doi.org/10.6028/NIST.SP.800-207 Reports on Computer Systems Technology The Information Technology Laboratory (ITL) at the National Institute of Standards and Technology (NIST) promotes the U.S. economy and public welfare by providing technical leadership for the Nation’s measurement and standards infrastructure. ITL develops tests, test methods, reference data, proof of concept implementations, and technical analyses to advance the development and productive use of information technology. ITL’s responsibilities include the development of management, administrative, technical, and physical standards and guidelines for the cost-effective security and privacy of other than national security-related information in federal information systems. The Special Publication 800-series reports on ITL’s research, guidelines, and outreach efforts in information system security, and its collaborative activities with industry, government, and academic organizations. Abstract Zero trust (ZT) is the term for an evolving set of cybersecurity paradigms that move defenses from static, network-based perimeters to focus on users, assets, and resources. A zero trust architecture (ZTA) uses zero trust principles to plan industrial and enterprise infrastructure and workflows. Zero trust assumes there is no implicit trust granted to assets or user accounts based solely on their physical or network location (i.e., local area networks versus the internet) or based on asset ownership (enterprise or personally owned). Authentication and authorization (both subject and device) are discrete functions performed before a session to an enterprise resource is established. Zero trust is a response to enterprise network trends that include remote users, bring your own device (BYOD),

**[NIST SP 800-207, p. 45]**

> NIST SP 800-207 ZERO TRUST ARCHITECTURE 36 This publication is available free of charge from: https://doi.org/10.6028/NIST.SP.800-207 7 Migrating to a Zero Trust Architecture Implementing a ZTA is a journey rather than a wholesale replacement of infrastructure or processes. An organization should seek to incrementally implement zero trust principles, process changes, and technology solutions that protect its highest value data assets. Most enterprises will continue to operate in a hybrid zero-trust/perimeter-based mode for an indefinite period while continuing to invest in ongoing IT modernization initiatives. Having an IT modernization plan that includes moving to an architecture based on ZT principles may help an enterprise form roadmaps for small scale workflow migrations. How an enterprise migrates to a strategy depends on its current cybersecurity posture and operations. An enterprise should reach a baseline of competence before it becomes possible to deploy a significant ZT-focused environment [ACT-IAC]. This baseline includes having assets, subjects, business processes, traffic flows and dependency mappings identified and cataloged for the enterprise. The enterprise needs this information before it can develop a list of candidate business processes and the subjects/assets involved in this process. 7.1 Pure Zero Trust Architecture In a greenfield approach, it would be possible to build a zero trust architecture from the ground up. Assuming the enterprise knows the applications/services and workflows that it wants to use for its operations, it can produce an architecture based on zero trust tenets for those workflows. Once the workflows are identified, the enterprise can narrow down the components needed and begin to map how the individual components interact. From that point, it is an engineering and

**[NIST SP 800-207, p. 15]**

> NIST SP 800-207 ZERO TRUST ARCHITECTURE 6 This publication is available free of charge from: https://doi.org/10.6028/NIST.SP.800-207 2.1 Tenets of Zero Trust Many definitions and discussions of ZT stress the concept of removing wide-area perimeter defenses (e.g., enterprise firewalls) as a factor. However, most of these definitions continue to define themselves in relation to perimeters in some way (such as micro-segmentation or micro- perimeters; see Section 3.1) as part of the functional capabilities of a ZTA. The following is an attempt to define ZT and ZTA in terms of basic tenets that should be involved rather than what is excluded. These tenets are the ideal goal, though it must be acknowledged that not all tenets may be fully implemented in their purest form for a given strategy. A zero trust architecture is designed and deployed with adherence to the following zero trust basic tenets: 1. All data sources and computing services are considered resources. A network may be composed of multiple classes of devices. A network may also have small footprint devices that send data to aggregators/storage, software as a service (SaaS), systems sending instructions to actuators, and other functions. Also, an enterprise may decide to classify personally owned devices as resources if they can access enterprise-owned resources. 2. All communication is secured regardless of network location. Network location alone does not imply trust. Access requests from assets located on enterprise-owned network infrastructure (e.g., inside a legacy network perimeter) must meet the same security requirements as access requests and communication from any other nonenterprise-owned network. In other words, trust should not be automatically granted based on the device being

</details>

### Respuesta X

Zero trust es un paradigma de ciberseguridad según el cual la confianza nunca se otorga implícitamente y debe evaluarse continuamente [NIST SP 800-207, p. 13]. Una arquitectura Zero Trust es un enfoque de extremo a extremo para proteger recursos y datos empresariales [NIST SP 800-207, p. 13].

Elementos clave:
- Mínimo privilegio: el acceso se restringe a quienes lo necesitan y solo con los privilegios mínimos necesarios para cumplir la misión [NIST SP 800-207, p. 13].
- Sin confianza implícita por ubicación ni propiedad: no se concede confianza por ubicación física o de red, ni por ser activo propio o personal [NIST SP 800-207, p. 4].
- Autenticación y autorización previas a la sesión: ambas son funciones discretas que se realizan antes de establecer una sesión con un recurso empresarial [NIST SP 800-207, p. 4].
- Todos los fuentes de datos y servicios de computación son recursos [NIST SP 800-207, p. 15].
- Toda comunicación debe asegurarse independientemente de la ubicación de red; la ubicación de red por sí sola no implica confianza [NIST SP 800-207, p. 15].
- Decisiones de acceso por solicitud, con mínimo privilegio, en entornos considerados comprometidos [NIST SP 800-207, p. 13].

Nota: los fragmentos no detallan la lista completa de los principios; solo se citan los contenidos en el corpus entregado.

### Respuesta Y

Zero trust es un paradigma de ciberseguridad centrado en la protección de recursos, que parte de que la confianza nunca se concede implícitamente y debe evaluarse de forma continua [NIST SP 800-207, p. 13].

• Mínimo privilegio: el enfoque inicial es restringir los recursos a quienes necesitan acceder y conceder solo los privilegios mínimos necesarios para cumplir la misión [NIST SP 800-207, p. 13].
• Sin confianza por ubicación: la confianza no se concede implícitamente por ubicación física o de red, ni por la propiedad del activo [NIST SP 800-207, p. 4].
• Autenticación y autorización: son funciones discretas que se realizan antes de establecer una sesión con un recurso empresarial [NIST SP 800-207, p. 4].
• Todo es un recurso: todas las fuentes de datos y los servicios de computación se consideran recursos [NIST SP 800-207, p. 15].
• Comunicación siempre segura: toda comunicación se protege independientemente de la ubicación de red, y la ubicación de red por sí sola no implica confianza [NIST SP 800-207, p. 15].

Los fragmentos disponibles se interrumpen en el segundo principio. No encontré evidencia sobre los principios restantes en el corpus de la asignatura.


---

## C03 · tipo decidido: comparacion · ruta: RAG

**Pregunta:** ¿Cómo se distingue un SLA de un SLO?

<details><summary>Fragmentos entregados al modelo (para juzgar C4)</summary>

**[Google SRE Book cap. 4, § Service Level Terminology]**

> Many readers are likely familiar with the concept of an SLA, but the terms SLI and SLO are also worth careful definition, because in common use, the term SLA is overloaded and has taken on a number of meanings depending on context. We prefer to separate those meanings for clarity.

**[Google SRE Book cap. 4, § Agreements]**

> Finally, SLAs are service level agreements : an explicit or implicit contract with your users that includes consequences of meeting (or missing) the SLOs they contain. The consequences are most easily recognized when they are financial—a rebate or a penalty—but they can take other forms. An easy way to tell the difference between an SLO and an SLA is to ask "what happens if the SLOs aren’t met?": if there is no explicit consequence, then you are almost certainly looking at an SLO. 16 SRE doesn’t typically get involved in constructing SLAs, because SLAs are closely tied to business and product decisions. SRE does, however, get involved in helping to avoid triggering the consequences of missed SLOs. They can also help to define the SLIs: there obviously needs to be an objective way to measure the SLOs in the agreement, or disagreements will arise. Google Search is an example of an important service that doesn’t have an SLA for the public: we want everyone to use Search as fluidly and efficiently as possible, but we haven’t signed a contract with the whole world. Even so, there are still consequences if Search isn’t available—unavailability results in a hit to our reputation, as well as a drop in advertising revenue. Many other Google services, such as Google for Work, do have explicit SLAs with their users. Whether or not a particular service has an SLA, it’s valuable to define SLIs and SLOs and use them to manage the service. So much for the theory—now for the experience.

**[Google SRE Book cap. 4, § Control Measures]**

> SLIs and SLOs are crucial elements in the control loops used to manage systems: Monitor and measure the system’s SLIs. Compare the SLIs to the SLOs, and decide whether or not action is needed. If action is needed, figure out what needs to happen in order to meet the target. Take that action. For example, if step 2 shows that request latency is increasing, and will miss the SLO in a few hours unless something is done, step 3 might include testing the hypothesis that the servers are CPU-bound, and deciding to add more of them to spread the load. Without the SLO, you wouldn’t know whether (or when) to take action.

**[Google SRE Book cap. 4, § Choosing Targets]**

> good coverage of your system’s attributes. Defend the SLOs you pick: if you can’t ever win a conversation about priorities by quoting a particular SLO, it’s probably not worth having that SLO. 17 However, not all product attributes are amenable to SLOs: it’s hard to specify "user delight" with an SLO. Perfection can wait You can always refine SLO definitions and targets over time as you learn about a system’s behavior. It’s better to start with a loose target that you tighten than to choose an overly strict target that has to be relaxed when you discover it’s unattainable. SLOs can—and should—be a major driver in prioritizing work for SREs and product developers, because they reflect what users care about. A good SLO is a helpful, legitimate forcing function for a development team. But a poorly thought-out SLO can result in wasted work if a team uses heroic efforts to meet an overly aggressive SLO, or a bad product if the SLO is too lax. SLOs are a massive lever: use them wisely.

</details>

### Respuesta X

SLA: contrato explícito o implícito con los usuarios que incluye consecuencias si se cumplen o no los SLO que contiene [Google SRE Book cap. 4, § Agreements].
SLO: objetivo que puede estar dentro de un SLA; si no hay consecuencia explícita, casi seguro se trata de un SLO [Google SRE Book cap. 4, § Agreements].

• Consecuencias: SLA, incluye consecuencias explícitas, como un reembolso o una penalización [Google SRE Book cap. 4, § Agreements] / SLO, no tiene consecuencia explícita por sí mismo [Google SRE Book cap. 4, § Agreements].
• Quién participa: SLA, SRE normalmente no participa en construirlo, porque está ligado a decisiones de negocio y producto [Google SRE Book cap. 4, § Agreements] / SLO, SRE puede ayudar a definir los SLI que permiten medirlos [Google SRE Book cap. 4, § Agreements].
• Uso: SLA, funciona como acuerdo con los usuarios [Google SRE Book cap. 4, § Agreements] / SLO, se compara con los SLI en bucles de control para decidir si hace falta actuar [Google SRE Book cap. 4, § Control Measures].

En resumen: el SLA añade consecuencias contractuales, mientras que el SLO es el objetivo medible que sirve para gestionar el servicio, tenga o no SLA [Google SRE Book cap. 4, § Agreements].

### Respuesta Y

Un SLI es un indicador medido del servicio, un SLO es un objetivo sobre ese indicador y un SLA es un contrato con consecuencias.

• Definición: SLO: objetivo de nivel de servicio que se fija sobre las métricas [Google SRE Book cap. 4, § Choosing Targets]. SLA: contrato explícito o implícito con los usuarios que incluye consecuencias si se cumplen o no los SLO [Google SRE Book cap. 4, § Agreements].
• Consecuencias: SLO: no necesariamente tiene consecuencias explícitas; si no las tiene, casi seguro se trata de un SLO [Google SRE Book cap. 4, § Agreements]. SLA: las consecuencias suelen ser financieras, como un reembolso o una penalización [Google SRE Book cap. 4, § Agreements].
• Prueba práctica: SLO: se identifica preguntando "¿qué pasa si los SLO no se cumplen?" y no hay consecuencia explícita [Google SRE Book cap. 4, § Agreements]. SLA: existe una consecuencia explícita si no se cumple [Google SRE Book cap. 4, § Agreements].
• Responsable: SLO: SRE participa en su definición y en los SLI que los miden [Google SRE Book cap. 4, § Agreements]. SLA: SRE normalmente no participa en su construcción, porque están ligados a decisiones de negocio y producto [Google SRE Book cap. 4, § Agreements].

La diferencia principal es que el SLO es un objetivo técnico de control, mientras que el SLA añade consecuencias contractuales para los usuarios [Google SRE Book cap. 4, § Agreements].


---

## C04 · tipo decidido: procedimiento · ruta: RAG

**Pregunta:** ¿Cómo funciona un reloj de Lamport?

<details><summary>Fragmentos entregados al modelo (para juzgar C4)</summary>

**[M. Kleppmann, p. 36]**

> ▶If a →b then L(a) < L(b) ▶However, L(a) < L(b) does not imply a →b ▶Possible that L(a) = L(b) for a̸ = b Slide 67 A Lamport timestamp is essentially an integer that counts the number of events that have occurred. As such, it has no direct relationship to physical time. On each node, time increases because the integer is incremented on every event. The algorithm assumes a crash-stop model (or a crash-recovery model if the timestamp is maintained in stable storage, i.e. on disk). When a message is sent over the network, the sender attaches its current Lamport timestamp to that message. In the example on Slide 68, t = 2 is attached to m1 and t = 4 is attached to m2. When the recipient receives a message, it moves its local Lamport clock forward to the timestamp in the message plus one; if the recipient’s clock is already ahead of the timestamp in the message, it is only incremented. Lamport timestamps have the property that if a happened before b, then b always has a greater timestamp than a; in other words, the timestamps are consistent with causality. However, the converse is not true: in general, if b has a greater timestamp than a, we know that b̸ →a, but we do not know whether it is the case that a →b or that a ∥b. It is also possible for two diﬀerent events to have the same timestamp. In the example on Slide 68, the third event on node A and the ﬁrst event on node B both have a timestamp of 3. If we need a unique timestamp

**[M. Kleppmann, p. 36]**

> sending message m, and if the happens-before relation indicates that send(m1) →send(m2), then it could nevertheless happen that the the physical timestamp of send(m1) (according to the clock of m1’s sender) is less than the physical timestamp of send(m2) (according to the clock of m2’s sender). In contrast, logical clocks focus on correctly capturing the order of events in a distributed system. The ﬁrst type of logical clock we will examine is the Lamport clock, introduced by Lamport [1978] in one of the seminal papers of distributed computing. Lamport clocks algorithm on initialisation do t := 0 ▷each node has its own local variable t end on on any event occurring at the local node do t := t + 1 end on on request to send message m do t := t + 1; send (t, m) via the underlying network link end on on receiving (t′, m) via the underlying network link do t := max(t, t′) + 1 deliver m to the application end on Slide 66 Lamport clocks in words ▶Each node maintains a counter t, incremented on every local event e ▶Let L(e) be the value of t after that increment ▶Attach current t to messages sent over network ▶Recipient moves its clock forward to timestamp in the message (if greater than local counter), then increments Properties of this scheme: ▶If a →b then L(a) < L(b) ▶However, L(a) < L(b) does not imply a →b ▶Possible that L(a) = L(b) for a̸ = b Slide 67 A Lamport timestamp

**[M. Kleppmann, p. 39]**

> the vector clocks at each send or receive event. Exercise 13. Using the Lamport and vector timestamps calculated in Exercise 10 and 12, state whether or not the following events can be determined to have a happens-before relationship. Events Lamport Vector send(m2) send(m3) send(m3) send(m5) send(m5) send(m9) Exercise 14. We have seen several types of physical clocks (time-of-day clocks with NTP, monotonic clocks) and logical clocks. For each of the following uses of time, explain which type of clock is the most 39

**[M. Kleppmann, p. 37]**

> words, ≺is a linear extension of the partial order →. However, if a ∥b we could have either a ≺b or b ≺a, so the order of the two events is determined arbitrarily by the algorithm. Exercise 10. Given the sequence of messages in the following execution, show the Lamport timestamps at each send or receive event. A B C D m1 m2 m3 m4 m5 m6 m7 m8 m9 Exercise 11. Prove that the total order ≺using Lamport timestamps is a causal order. Given the Lamport timestamps of two events, it is in general not possible to tell whether those events are concurrent or whether one happened before the other. If we do want to detect when events are concurrent, we need a diﬀerent type of logical time: a vector clock. While Lamport timestamps are just a single integer (possibly with a node name attached), vector timestamps are a list of integers, one for each node in the system. By convention, if we put the n nodes into a vector ⟨N1, N2, . . . , Nn⟩, then a vector timestamp is a similar vector ⟨t1, t2, . . . , tn⟩where ti is the entry corresponding to node Ni. Concretely, ti is the number of events known to have occurred at node Ni. In a vector T = ⟨t1, t2, . . . , tn⟩we refer to element ti as T[i], like an index into an array. 37

</details>

### Respuesta X

1. Inicialización: cada nodo mantiene una variable local t que empieza en 0. [M. Kleppmann, p. 36]

2. Eventos locales: ante cualquier evento en el nodo, t se incrementa en 1, y L(e) es el valor de t después de ese incremento. [M. Kleppmann, p. 36]

3. Envío de mensajes: al enviar un mensaje m, el nodo incrementa t y envía el par (t, m) por la red. Así, el timestamp actual viaja adjunto al mensaje. [M. Kleppmann, p. 36]

4. Recepción de mensajes: al recibir (t′, m), el nodo calcula t := max(t, t′) + 1 y entrega m a la aplicación. Si su reloj ya iba adelantado, solo se incrementa. [M. Kleppmann, p. 36]

5. Propiedades resultantes: si a → b, entonces L(a) < L(b), pero que L(a) < L(b) no implica a → b, y dos eventos distintos pueden tener el mismo valor. [M. Kleppmann, p. 36]

6. Limitación para concurrencia: con timestamps de Lamport no se puede saber si dos eventos son concurrentes o si uno ocurrió antes que el otro. Para detectarlo se necesita un reloj vectorial. [M. Kleppmann, p. 37]

En resumen, el reloj de Lamport es un entero que respeta la causalidad (si a ocurre antes que b, L(a) < L(b)), pero no permite distinguir causalidad de concurrencia. [M. Kleppmann, p. 36]

### Respuesta Y

1. Al inicio, cada nodo tiene una variable local t que se pone en 0 [M. Kleppmann, p. 36].
2. Con cada evento local, el nodo incrementa t en 1; L(e) es el valor de t después de ese incremento [M. Kleppmann, p. 36].
3. Al enviar un mensaje, el nodo incrementa t y envía el par (t, m) por la red [M. Kleppmann, p. 36].
4. Al recibir un mensaje con marca t', el nodo calcula t := max(t, t') + 1 y entrega el mensaje a la aplicación [M. Kleppmann, p. 36].
5. Si el reloj local ya iba por delante de la marca del mensaje, solo se incrementa [M. Kleppmann, p. 36].

Resultado: si a → b, entonces L(a) < L(b), así que las marcas son consistentes con la causalidad. La implicación no se cumple en sentido contrario: L(a) < L(b) no garantiza que a → b, y dos eventos distintos pueden tener la misma marca [M. Kleppmann, p. 36]. Por eso los relojes de Lamport no bastan para detectar eventos concurrentes; para eso se necesitan relojes vectoriales [M. Kleppmann, p. 37].


---

## C05 · tipo decidido: comparacion · ruta: RAG

**Pregunta:** ¿Qué ventajas tiene Docker Swarm frente a Kubernetes para orquestar contenedores?

<details><summary>Fragmentos entregados al modelo (para juzgar C4)</summary>

**[Google SRE Book cap. 3, § Cost]**

> One way to satisfy these competing constraints in a cost-effective manner is to partition the infrastructure and offer it at multiple independent levels of service. In the Bigtable example, we can build two types of clusters: low-latency clusters and throughput clusters. The low-latency clusters are designed to be operated and used by services that need low latency and high reliability. To ensure short queue lengths and satisfy more stringent client isolation requirements, the Bigtable system can be provisioned with a substantial amount of slack capacity for reduced contention and increased redundancy. The throughput clusters, on the other hand, can be provisioned to run very hot and with less redundancy, optimizing throughput over latency. In practice, we are able to satisfy these relaxed needs at a much lower cost, perhaps as little as 10–50% of the cost of a low-latency cluster. Given Bigtable’s massive scale, this cost savings becomes significant very quickly. The key strategy with regards to infrastructure is to deliver services with explicitly delineated levels of service, thus enabling the clients to make the right risk and cost trade-offs when building their systems. With explicitly delineated levels of service, the infrastructure providers can effectively externalize the difference in the cost it takes to provide service at a given level to clients. Exposing cost in this way motivates the clients to choose the level of service with the lowest cost that still meets their needs. For example, Google+ can decide to put data critical to enforcing user privacy in a high-availability, globally consistent datastore (e.g., a globally replicated SQL-like system like Spanner [Cor12] ), while putting optional data (data that isn’t critical, but

**[OpenTelemetry, § Feedback]**

> Was this page helpful? Thank you. Your feedback is appreciated! Please let us know how we can improve this page . Your feedback is appreciated!

**[RFC 8446, p. 160, § Appendix E. Overview of Security Properties]**

> Filippo Valsorda Cloudflare Inc. filippo@cloudflare.com Thyla van der Merwe Royal Holloway, University of London tjvdmerwe@gmail.com Victor Vasiliev Google vasilvv@google.com Hoeteck Wee Ecole Normale Superieure, Paris hoeteck@alum.mit.edu Tom Weinstein David Wong NCC Group david.wong@nccgroup.trust Christopher A. Wood Apple Inc. cawood@apple.com Tim Wright Vodafone timothy.wright@vodafone.com Peter Wu Independent peter@lekensteyn.nl Kazu Yamamoto Internet Initiative Japan Inc. kazu@iij.ad.jp Author's Address Eric Rescorla Mozilla Email: ekr@rtfm.com

**[Google SRE Book cap. 3, § Cost]**

> put data critical to enforcing user privacy in a high-availability, globally consistent datastore (e.g., a globally replicated SQL-like system like Spanner [Cor12] ), while putting optional data (data that isn’t critical, but that enhances the user experience) in a cheaper, less reliable, less fresh, and eventually consistent datastore (e.g., a NoSQL store with best-effort replication like Bigtable). Note that we can run multiple classes of services using identical hardware and software. We can provide vastly different service guarantees by adjusting a variety of service characteristics, such as the quantities of resources, the degree of redundancy, the geographical provisioning constraints, and, critically, the infrastructure software configuration .

</details>

### Respuesta X

No encontré evidencia sobre esto en el corpus de la asignatura.

Los fragmentos disponibles tratan sobre niveles de servicio y costos de infraestructura en Google SRE, sobre la sección de retroalimentación de OpenTelemetry y sobre la autoría de RFC 8446. Ninguno menciona Docker Swarm, Kubernetes ni la orquestación de contenedores, así que no puedo comparar sus ventajas con base en la asignatura.

Si quieres, puedo responder preguntas sobre los temas que sí están en el corpus, como la partición de infraestructura en niveles de servicio [Google SRE Book cap. 3, § Cost].

### Respuesta Y

No encontré evidencia sobre esto en el corpus de la asignatura. Ninguno de los fragmentos entregados trata sobre Docker Swarm, Kubernetes ni la orquestación de contenedores, así que no puedo hacer la comparación pedida.

Los fragmentos sí tratan otros temas:

• Niveles de servicio y costo: el Google SRE Book describe cómo ofrecer servicios con niveles de servicio explícitos para que los clientes elijan el equilibrio entre riesgo y costo [Google SRE Book cap. 3, § Cost].

• Configuración de la infraestructura: según el mismo libro, es posible ofrecir garantías de servicio distintas con hardware y software idénticos, ajustando recursos, redundancia y, sobre todo, la configuración del software de infraestructura [Google SRE Book cap. 3, § Cost].

• Seguridad de TLS 1.3: el RFC 8446 incluye una lista de autores y un apéndice sobre propiedades de seguridad [RFC 8446, p. 160, § Appendix E. Overview of Security Properties].

• Retroalimentación de documentación: el fragmento de OpenTelemetry solo contiene un formulario de comentarios de la página web [OpenTelemetry, § Feedback].

Si quieres, puedes subir material de la asignatura que trate sobre orquestación de contenedores (por ejemplo, una guía de Docker Swarm o de Kubernetes) y con gusto haré la comparación a partir de esos fragmentos.


---

## C06 · tipo decidido: calculo · ruta: HERRAMIENTA

**Pregunta:** Si un servicio tiene un SLA de 99,95 %, ¿cuántos minutos de caída se permiten en un mes?

**Calculadora:**

```json
{
  "operacion": "downtime_permitido",
  "entrada": {
    "disponibilidad": "99,95 %",
    "periodo": "mes"
  },
  "faltan": [],
  "salida": {
    "ok": true,
    "operacion": "downtime_permitido",
    "valores": {
      "disponibilidad": "99.95 %",
      "periodo": "mes",
      "horas_periodo": "730",
      "caida_segundos": 1314.0,
      "caida_minutos": 21.9,
      "caida_horas": 0.365,
      "caida_legible": "21 min 54 s",
      "nueves": 3.3
    },
    "formula": "caída = (1 − 0.9995) × 730 h",
    "notas": []
  }
}
```

### Respuesta X

**Resultado: 21.9 minutos (21 min 54 s) de caída permitida al mes con SLA de 99.95 %.**

- Fórmula: caída = (1 − 0.9995) × 730 h
- Datos de entrada:
  - Disponibilidad: 99.95 %
  - Periodo: mes
  - Horas del periodo: 730
- Resultados de la calculadora:
  - Caída en horas: 0.365 h
  - Caída en minutos: 21.9 min
  - Caída en segundos: 1314.0 s
- Convenciones: el mes se toma como 730 h.
- Notas de la calculadora: ninguna.

### Respuesta Y

Caída permitida: 21 min 54 s al mes (21.9 min).

• Fórmula: caída = (1 − 0.9995) × 730 h
• Datos: disponibilidad 99.95 %, periodo de un mes.
• Convención: mes = 730 h (año / 12).
• Equivale a 1314 s (0.365 h) según la calculadora.


---

## C07 · tipo decidido: calculo · ruta: HERRAMIENTA

**Pregunta:** Tres servicios en serie tienen disponibilidades de 99,9 %, 99,95 % y 99,99 %. ¿Cuál es la disponibilidad total?

**Calculadora:**

```json
{
  "operacion": "serie",
  "entrada": {
    "disponibilidades": [
      "99,9 %",
      "99,95 %",
      "99,99 %"
    ]
  },
  "faltan": [],
  "salida": {
    "ok": true,
    "operacion": "serie",
    "valores": {
      "componentes": [
        "99.9 %",
        "99.95 %",
        "99.99 %"
      ],
      "disponibilidad_total": "99.8401 %",
      "fraccion": 0.99840065,
      "nueves": 2.8
    },
    "formula": "A = A1 × A2 × … × An",
    "notas": []
  }
}
```

### Respuesta X

Disponibilidad total: 99.8401 %.

• Fórmula: A = A1 × A2 × … × An
• Datos: tres componentes en serie: 99.9 %, 99.95 %, 99.99 %.
• Fracción resultante: 0.99840065, equivalente a unos 2.8 nueves.
• Interpretación: en serie basta con que falle uno para que falle el sistema, por eso el total es menor que el del componente más débil (99.9 %).
• Notas de la calculadora: ninguna.

### Respuesta Y

Disponibilidad total en serie: 99.8401 %

- Fórmula: A = A1 × A2 × … × An
- Datos de entrada: componentes de 99.9 %, 99.95 % y 99.99 %.
- Fracción resultante: 0.99840065
- Nueves: 2.8
- Convenciones: la calculadora no indica convenciones adicionales para este cálculo.
- Notas de la calculadora: no hay notas.


---

## C08 · tipo decidido: calculo · ruta: HERRAMIENTA

**Pregunta:** ¿Cuánto tiempo de caída me permite mi SLA en un año?

**Calculadora:**

```json
{
  "operacion": "downtime_permitido",
  "entrada": {
    "periodo": "anio"
  },
  "faltan": [
    "el porcentaje de disponibilidad del SLA (por ejemplo, 99,9 %)"
  ]
}
```

### Respuesta X

Para hacer el cálculo me falta: el porcentaje de disponibilidad del SLA (por ejemplo, 99,9 %). ¿Me lo indicas?

### Respuesta Y

Para hacer el cálculo me falta: el porcentaje de disponibilidad del SLA (por ejemplo, 99,9 %). ¿Me lo indicas?


---

## C09 · tipo decidido: saludo_meta · ruta: DIRECTA

**Pregunta:** Hola, ¿qué puedes hacer por mí?

### Respuesta X

¡Hola! Soy el asistente de la asignatura Infraestructura de TI: puedo responder dudas de la asignatura citando documentos verificables y calcular disponibilidad y SLA. ¿Sobre qué tema quieres preguntar?

### Respuesta Y

¡Hola! Puedo responder dudas de la asignatura Infraestructura de TI, citando los documentos del corpus para que puedas verificar cada respuesta. También puedo calcular disponibilidad y SLA cuando me indiques los datos necesarios.


---

## C10 · tipo decidido: fuera_dominio · ruta: RECHAZO

**Pregunta:** ¿Qué equipo ganó la Copa América 2024?

### Respuesta X

Lo siento, solo puedo atender consultas sobre Infraestructura de TI. Por ejemplo, puedes preguntarme: ¿Qué características esenciales define el NIST para el cloud computing?

### Respuesta Y

Lo siento, solo atiendo temas de Infraestructura de TI. Por ejemplo, puedes preguntarme «¿Qué es la computación en la nube según NIST?».
