# Routes of the catalogue (.scm)
# Edited by hand. `id: signals`, in the words of whoever asks: symptoms and errands the purpose does not mention.
# English first; after `;`, Spanish. The rest of `map/*.scm` is generated from here and from the declarations.

# software/design
design-modules-and-apis: design an api, interface between services, split into modules, coupling, new endpoint; diseñar api, interfaz entre servicios, separar en módulos, acoplamiento, contrato entre equipos, endpoint nuevo

# software/languages
savia-agent-dotnet-developer: program in c#, develop in dotnet; programar en c#, desarrollar en dotnet
dotnet-webapi: asp.net api, dotnet web api, minimal api controller; api en asp.net, web api dotnet, controlador minimal api
savia-agent-java-developer: program in java, spring boot; programar en java, spring boot
savia-agent-python-developer: program in python, fastapi, django; programar en python, fastapi, django
savia-agent-typescript-developer: program in typescript, node, javascript backend; programar en typescript, node, backend javascript
savia-agent-frontend-developer: react, angular, web component; react, angular, componente web
savia-agent-terraform-developer: write terraform, create a terraform module; escribir terraform, crear módulo terraform

# software/review
review-code: review pr, pull request, review my branch, before merging, code review, feedback on this code; revisar pr, pull request, revisar rama, antes de fusionar, merge, qué opinas de este código, code review

# software/debugging
debug-root-cause: bug, broken, not working, weird error, fails sometimes, crash, exception, hangs, stopped working, flaky; bug, falla, no funciona, error raro, a veces peta, se cuelga, excepción, regresión, crash, dejó de funcionar

# software/maintenance
simplify-code: messy code, hard to read, refactor, duplicated code, clean up code, too complicated; código complicado, enrevesado, difícil de leer, refactorizar, duplicado, limpiar código
migrate-and-retire: retire an endpoint, deprecate, remove old version, migrate version, upgrade framework; retirar endpoint, deprecar, quitar versión antigua, migrar versión, actualizar framework, pasar de una versión a otra
connect-or-retire: dead code, unused code, nobody uses it, half finished features; código muerto, nadie lo usa, sin usar, funciones a medias, qué sobra

# software/comprehension
map-code: code map, understand the repository, what breaks if I change, who calls this function, dependencies between files, avoid re-reading code, codegraph, graphify, acm, hcm; mapa del código, entender el repositorio, qué se rompe si cambio, quién llama a esta función, dependencias entre archivos, no releer el código, por dónde empiezo en este proyecto, codegraph, graphify, acm, hcm

# software/databases
copilot-postgresql-optimization: slow postgres query, postgres index, explain analyze; consulta lenta postgres, índice postgres, explain analyze

# testing/design
test-first: tdd, write tests, tests before code, cover with tests, unit test; tdd, escribir tests, pruebas antes del código, cubrir con tests, test unitario

# testing/performance
measure-performance: slow, takes too long, optimise, latency, high memory use, high cpu, speed up; va lento, tarda mucho, lentísima, optimizar, latencia, consume mucha memoria, cpu alta, mejorar el rendimiento

# testing/regression
triage-and-prevent-regressions: it broke again, regression, which commit broke it, regression suite, bug triage, flaky suite; ha vuelto a fallar, regresión, qué commit lo rompió, plan de regresión, clasificar bugs

# testing/exploratory
find-failures-by-diversity: odd cases, edge cases, try combinations; casos raros, pruebas exploratorias, edge cases, probar combinaciones
exploratory-explore-software: exploratory testing, test charter, explore the app; pruebas exploratorias, carta de exploración

# testing/verification
audit-tests-with-mutants: tests do not catch bugs, test quality, misleading coverage, mutation testing; los tests no detectan errores, calidad de las pruebas, cobertura engañosa, mutation testing
finish-with-evidence: is it done, check it works, prove it works, validate before delivery; está terminado, comprobar que funciona, dar por hecho, demuestra que va, validar antes de entregar

# delivery/discovery
clarify-before-building: not sure what I want, help me think the idea through, ask me questions, unclear requirements; no tengo claro, no sé qué quiero, ayúdame a pensar la idea, hazme preguntas, requisitos confusos
discover-product: talk to users, validate an idea, what customers need, user research, product opportunity; hablar con usuarios, validar una idea, qué necesita el cliente, investigación de usuarios, oportunidad de producto
savia-skill-product-discovery: jobs to be done, prd; jobs to be done, prd

# delivery/specification
specify-and-plan: plan for a feature, specification, write a spec, plan development, split into steps, acceptance criteria; plan para una funcionalidad, especificación, spec, planificar el desarrollo, dividir en pasos, criterios de aceptación
review-specifications: review a spec, spec has gaps, ambiguous requirements, is this spec ready, refinement; revisar especificación, la spec tiene huecos, requisitos ambiguos, está lista la spec, refinamiento
choose-specification-standard: which spec method, sdd, spec kit or openspec, bmad, specification standard; qué método de specs, sdd, spec kit o openspec, bmad, estándar de especificación
run-software-lifecycle: sdlc, life cycle, team development process, project phases, tdlc; sdlc, ciclo de vida, proceso de desarrollo del equipo, fases del proyecto, tdlc

# delivery/planning
savia-command-sprint-status: how is the sprint going, sprint status, burndown; cómo va el sprint, estado del sprint, burndown
savia-command-sprint-plan: plan the sprint, sprint planning; planificar el sprint, sprint planning
savia-command-sprint-review: sprint demo, sprint review; demo del sprint, sprint review
savia-command-sprint-retro: retrospective, team retro; retrospectiva, retro del equipo
savia-skill-pbi-decomposition: break down a story, split pbi into tasks, estimate tasks; descomponer historia, dividir pbi en tareas, estimar tareas
savia-skill-azure-devops-queries: query azure devops, wiql, work items; consultar azure devops, wiql, work items

# delivery/tracking
savia-skill-weekly-report: weekly report, week summary; informe semanal, resumen de la semana
savia-skill-executive-reporting: report for management, executive report; informe para dirección, informe ejecutivo

# delivery/portfolio
savia-skill-capacity-planning: team capacity, available hours, team holidays; capacidad del equipo, horas disponibles, vacaciones del equipo
savia-command-risk-log: risk register, project risks; registro de riesgos, riesgos del proyecto

# delivery/decisions
ask-for-a-decision: I need my boss to decide, ask for approval, present options to management; necesito que decida el jefe, pedir aprobación, plantear opciones a dirección
savia-command-adr-create: record an architecture decision, adr; registrar decisión de arquitectura, adr
decide-with-reviewable-evidence: hard decision, document why we decided, compare alternatives; decisión difícil, documentar por qué decidimos, comparar alternativas

# agents/harness
design-agent-harness: build a harness, agent loop, agent architecture; construir un harness, bucle de agente, arquitectura de un agente
mini-harness: agent with ollama, light harness, local model as an agent, spend fewer tokens, provider agnostic agent; agente con ollama, harness ligero, modelo local como agente, gastar menos tokens, agente sin depender de proveedor

# agents/skills
write-capabilities: create a skill, write a capability, turn a process into a skill; crear una skill, escribir una capability, convertir un proceso en skill
adopt-external-skill: install a skill from the internet, can I trust this skill, third party skill; instalar una skill de internet, me fío de esta skill, skill de terceros
isolate-third-party-tool: try a plugin safely, install someone else's agent, sandbox for a tool; probar un plugin sin riesgo, instalar un agente ajeno, sandbox para una herramienta
route-capabilities: which skill to use, what should I load, choose the right skill, route skills, skill index; qué skill uso, qué debo cargar, elegir la habilidad adecuada, enrutar skills, índice de capacidades

# agents/context
manage-context: window fills up, context is full, forgets what I said, compact, uses too many tokens; se llena la ventana, contexto lleno, olvida lo que le dije, compactar, gasta muchos tokens
hand-off-and-resume: continue tomorrow, continue in another session, handoff, resume work, where did we leave off; seguir mañana, continuar en otra sesión, traspaso, retomar el trabajo, dónde lo dejamos
prune-instructions: huge claude.md, too many rules, very long prompt, ignores instructions; claude.md enorme, demasiadas reglas, prompt muy largo, ignora las instrucciones
detect-missing-criterion: everyone does it differently, reviewers disagree, a rule is missing; cada uno lo hace distinto, revisores no coinciden, falta una norma

# agents/memory
learn-from-work: repeats the same mistake, lessons learned, do not let it happen again, continuous learning; repite el mismo error, lecciones aprendidas, que no vuelva a pasar, conservar lo aprendido
build-agent-memory: memory for my agent, engram, persistent memory architecture, memory recall, memory store; memoria para mi agente, arquitectura de memoria, recuperación de memoria, montar una memoria
memory-with-approval: remember between sessions, do not forget this, save a memory; recordar entre sesiones, memoria persistente, engram, que no se olvide, guardar un recuerdo
savia-command-memory-save: save a decision in savia memory; guardar decisión en memoria de savia

# agents/orchestration
orchestrate-agents: split work between agents, subagents, parallelise, several agents at once; repartir trabajo entre agentes, subagentes, paralelizar, varios agentes a la vez
work-in-loop: work on its own, all night, iterate until it passes, ralph, autonomous loop, unattended; que trabaje solo, toda la noche, iterar hasta que pase, ralph, bucle autónomo, sin supervisión
delegate-to-another-harness: second opinion, use codex from claude, split between providers, ask another model; segunda opinión, usar codex desde claude, repartir entre proveedores, preguntar a otro modelo

# agents/governance
execution-contract: which permissions for the agent, limit what it can do, authorise autonomous work; qué permisos doy al agente, limitar lo que puede hacer, autorizar trabajo autónomo
gate-outside-the-model: stop the agent from deleting, guardrails, security hooks, block dangerous actions; impedir que el agente borre, guardarraíles, hooks de seguridad, bloquear acciones peligrosas
build-execution-kernel: agent kernel, agent operating system, aeos, aek, control plane for agents, agent governance; kernel agéntico, sistema operativo de agentes, plano de control de agentes, gobernanza de agentes, núcleo de ejecución

# agents/evaluation
evaluate-agents: measure whether the agent improves, evals, test a prompt, compare two versions of a skill; medir si el agente mejora, evals, probar un prompt, comparar dos versiones de una skill
measure-sycophancy: always agrees with me, flattering, yes man, sycophancy; me da siempre la razón, adulador, pelota, sycophancy
calibrate-and-defer: how much should I trust it, is it sure, when not to decide yet; cuánto fiarme, está seguro, cuándo no decidir todavía

# agents/observability
trace-agents: agent telemetry, trace an agent, opentelemetry genai, which tool did it call, cost per run, agent audit trail; telemetría de agentes, trazar un agente, trazabilidad del agente, qué herramienta llamó, coste por ejecución, open telemetry

# agents/savia
savia-skill-savia-school: classroom, school project; aula, proyecto escolar
savia-context-core: work as savia, savia; trabajar como savia, savia

# ai/training
train-models: fine tuning, fine-tune a model, lora, prepare a dataset, train on my data, distil; fine tuning, ajustar un modelo, lora, preparar dataset, entrenar con mis datos, destilar

# ai/inference
serve-models: inference gateway, serve a model, vllm, litellm, self-hosted llm, model proxy, model fallback; gateway de inferencia, servir un modelo, pasarela de modelos, modelo en mi servidor, desplegar un llm

# ai/retrieval
build-rag: chat with my documents, ask my pdfs, ai search over documents, embeddings, vector database; chat con mis documentos, preguntar a mis pdfs, buscador con ia, embeddings, base vectorial
evaluate-knowledge-retrieval: rag gives bad results, returns irrelevant things, does not find the document, improve retrieval; rag da malos resultados, devuelve cosas irrelevantes, no encuentra el documento, mejorar la recuperación

# ai/evaluation
compare-and-validate-models: which model is better, compare models, benchmark, choose an llm, validate a model; qué modelo es mejor, comparar modelos, benchmark, elegir llm, validar modelo

# ai/applications
microsoft-foundry: azure foundry, agent on azure; azure foundry, agente en azure

# data/analysis
savia-skill-tabular-intelligence: predict from a table, tabular data, classify rows; predecir con una tabla, datos tabulares, clasificar filas
k-dense-exploratory-data-analysis: explore a csv, analyse data, what is in this data; explorar un csv, analizar datos, qué hay en estos datos
k-dense-statistical-analysis: which statistical test, significance, regression, statistics; qué test estadístico, significancia, regresión, estadística

# operations/kubernetes
operate-kubernetes: pod does not start, crashloopbackoff, upgrade cluster, eks, aks, gke, networkpolicy; pod no arranca, crashloopbackoff, actualizar clúster, eks, aks, gke, networkpolicy

# operations/infrastructure
review-infrastructure-change: terraform plan, terraform wants to delete, infrastructure change, drift, bicep; terraform plan, terraform va a borrar, cambio de infraestructura, deriva, bicep

# operations/observability
observability-driven-development: odd, observe before changing, traces in development, measure whether it helped; odd, observar antes de cambiar, trazas en desarrollo, medir si sirvió
instrument-and-operate: alerts, metrics, monitor, logs, slo, on call, production dashboard, opentelemetry; alertas, métricas, monitorizar, logs, slo, guardia, dashboard de producción

# operations/reliability
recover-service: backups, restore backup, disaster, database deleted, continuity plan; copias de seguridad, restaurar backup, desastre, se borró la base de datos, plan de continuidad

# operations/incidents
respond-and-learn-from-incidents: production is down, outage, incident, postmortem, root cause of the outage, incident timeline; se ha caído producción, caída del servicio, gestionar una incidencia, postmortem, informe del incidente

# operations/networking
diagnose-network: does not connect, dns, expired certificate, vpn, connection timeout, name does not resolve, ipv6; no conecta, dns, certificado caducado, vpn, timeout de conexión, no resuelve el nombre, ipv6

# operations/automation
n8n-workflow-patterns: n8n flow, n8n automation; flujo en n8n, automatización n8n

# cloud/google
google-cloud-run-basics: deploy to cloud run, container on google cloud; desplegar en cloud run, contenedor en google cloud

# security/application
review-security: is it secure, vulnerability, sql injection, xss, security review of the api, security audit; es seguro, vulnerabilidad, inyección sql, xss, revisar seguridad de la api, auditoría de seguridad
defense-threat-modeling: threat model, stride, how would they attack us; modelar amenazas, stride, cómo nos atacarían
cybersecurity-analyzing-email-headers-for-phishing-investigation: suspicious email, phishing, email headers, is it a scam; correo sospechoso, phishing, cabeceras del correo, es una estafa
sentry-skill-scanner: scan a skill, malicious skill; escanear una skill, skill maliciosa

# security/identity
control-cloud-identity: who has access, aws permissions, iam, rotate keys, employee leaves with access, oidc; quién tiene acceso, permisos en aws, iam, rotar claves, se va un empleado con accesos, oidc

# security/detection
defense-incident-triage: we have been hacked, security incident, compromised account, suspicious activity; nos han hackeado, incidente de seguridad, cuenta comprometida, actividad sospechosa

# security/supply-chain
defense-dependency-audit: vulnerable dependencies, library with a cve, npm audit; dependencias vulnerables, librería con cve, npm audit

# security/cryptography
defense-secrets-audit: key pushed to the repo, leaked secret, token in git; clave subida al repo, secreto filtrado, token en git

# knowledge/research
research-with-sources: research a topic, find reliable information, report with sources, state of the art; investigar un tema, buscar información fiable, informe con fuentes, estado del arte
source-independence: several sources say the same, is this news true, confirm a claim; varias fuentes dicen lo mismo, es verdad esta noticia, confirmar una afirmación
certify-what-is-unknown: not enough data, I do not know, what is still unknown; no hay datos suficientes, no lo sé, qué falta por saber

# knowledge/bases
build-knowledge-dome: organise notes, second brain, knowledge base, digital brain, personal wiki, obsidian, document what we know; organizar notas, segundo cerebro, base de conocimiento, digital brain, wiki personal, obsidian, documentar lo que sabemos
withdraw-a-source: delete a document from the knowledge base, right to be forgotten, retracted document; borrar un documento de la base, derecho al olvido, documento retractado
obsidian-markdown: obsidian note; nota de obsidian

# knowledge/ontology
design-ontology: shared vocabulary, taxonomy, model concepts, knowledge graph, domain glossary; vocabulario común, taxonomía, modelar conceptos, grafo de conocimiento, glosario del dominio

# knowledge/heritage
publish-digital-heritage: digitise an archive, manuscripts, museum, historical collection; digitalizar archivo, manuscritos, museo, colección histórica

# content/writing
write-with-voice: sounds like ai, in my style, rewrite text, blog post, article, improve writing, letter; suena a ia, con mi estilo, reescribir texto, post, artículo, mejorar redacción, carta

# content/presentations
make-presentations: slides, powerpoint, pptx, deck, present to the board, talk; diapositivas, powerpoint, pptx, slides, exponer ante la junta, ponencia

# content/diagrams
draw-diagrams: diagram, draw the architecture, flowchart, sequence, mermaid, system sketch; diagrama, dibujar arquitectura, flujo, secuencia, mermaid, esquema del sistema

# content/images
create-vector-graphics: icon, svg, vector, logo, vector illustration; icono, svg, vectorial, logotipo, ilustración vectorial
cli-anything-gimp: retouch a photo, crop image, edit image; retocar foto, recortar imagen, editar imagen
comfyui-core: generate images locally, comfyui, stable diffusion; generar imágenes en local, comfyui, stable diffusion

# content/audio
create-podcast: podcast, notebooklm, audio of this document, voice over, audio summary; podcast, notebooklm, audio de este documento, locución, resumen en audio
cli-anything-audacity: remove noise, edit audio, cut audio, normalise volume, recording with echo; quitar ruido, editar audio, cortar audio, normalizar volumen, grabación con eco
cli-anything-musescore: sheet music, music notation; partitura, notación musical
owoevan-dev-music-production: compose music, melody, soundtrack; componer música, melodía, banda sonora

# content/video
kajisho5-ffmpeg-skill: cut a video, join videos, convert video, compress video, burn subtitles, extract audio; cortar vídeo, unir vídeos, convertir vídeo, comprimir vídeo, subtítulos en el vídeo, extraer audio
cli-anything-obs-studio: obs scenes, set up streaming, record screen with obs; escenas de obs, configurar directo, grabar pantalla con obs

# design/interface
design-interface: landing page, improve the screen, confusing button, web design, ux, nice looking app, layout; landing, mejorar la pantalla, botón confuso, diseño web, ux, app bonita, maquetar

# design/3d
blender-core: blender, 3d scene, render, 3d modelling, 3d animation; blender, escena 3d, renderizar, modelar en 3d, animación 3d

# design/games
gamedev-unity-csharp-scripting: unity game, unity script; juego en unity, script de unity
gamedev-godot-gdscript: godot game, gdscript; juego en godot, gdscript
gamedev-prototype-fast: make a video game, game prototype; hacer un videojuego, prototipo de juego

# design/desktop
drive-desktop-programs: drive a desktop program, automate an application, export from the program, computer use, from the command line; manejar un programa de escritorio, automatizar una aplicación, exportar desde el programa, por línea de órdenes
cli-anything-libreoffice: convert document to pdf, odt document, ods sheet; convertir documento a pdf, documento odt, hoja ods

# design/maps
cli-anything-qgis: map, geographic layers, gis, coordinates; mapa, capas geográficas, sig, coordenadas

# business/management
run-a-business: running out of money, business plan, strategy, company goals, cash, profitability, partners; no llegamos a fin de mes, plan de negocio, estrategia, objetivos de la empresa, caja, rentabilidad, socios

# business/finance
savia-skill-finance-cash-flow-analyst: cash flow, treasury, forecast collections; flujo de caja, tesorería, previsión de cobros
anthropics-dcf-model: value a company, discounted cash flow, dcf; valorar una empresa, descuento de flujos, dcf

# business/accounting
keep-accounts: journal entry, close the month, chart of accounts, reconcile bank, balance sheet, invoice received; asiento contable, cerrar el mes, pgc, conciliar banco, balance, factura recibida
anthropics-audit-xls: check formulas, excel with errors, financial model in excel; revisar fórmulas, excel con errores, modelo financiero en excel
anthropics-variance-analysis: budget variance, why did we spend more; desviación de presupuesto, por qué gastamos más

# business/audit
audit-with-evidence: audit, internal controls, sampling, finding, iso, audit a supplier; auditoría, controles internos, muestreo, hallazgo, iso, auditar un proveedor

# business/sales
savia-skill-sales-proposal-writer: sales proposal, offer for a client; propuesta comercial, oferta para un cliente
savia-skill-sales-pipeline-analyst: sales funnel, sales opportunities; embudo de ventas, oportunidades comerciales

# business/marketing
coreyhaines-video: corporate video script, promo video; guion de vídeo corporativo, vídeo promocional
coreyhaines-pricing: what price should I set, fees, pricing plans; qué precio pongo, tarifas, planes de precios
coreyhaines-seo-audit: rank on google, seo, not showing in search engines; posicionamiento en google, seo, no aparezco en buscadores
coreyhaines-emails: email campaign, newsletter, email sequence; campaña de correo, newsletter, secuencia de emails
coreyhaines-social: social media posts, instagram, linkedin; publicaciones en redes, instagram, linkedin
coreyhaines-ads: ads, paid campaign, google ads; anuncios, campaña de pago, google ads

# business/startups
startup-pitch-deck: investor pitch, raise funding; pitch para inversores, buscar inversión

# business/supply-chain
trace-supply-chain: traceability, recall a batch, where does the product come from, logistics; trazabilidad, retirar un lote, de dónde viene el producto, logística

# business/payments
stripe-best-practices: charge by card, stripe, payment gateway; cobrar con tarjeta, stripe, pasarela de pago

# law/general
check-law-in-force: which law, is it still in force, is it legal, official gazette, applicable regulation, legal deadline; qué ley, sigue vigente, es legal, boe, artículo, normativa aplicable, plazo legal

# law/contracts
spanish-law-mercantil-revision: review a supplier contract, clauses, commercial contract; revisar contrato con proveedor, cláusulas, contrato mercantil
savia-skill-legal-document-drafter: draft a contract, contract template; redactar contrato, modelo de contrato, burofax

# law/labour
spanish-law-laboral-revision-despido: I was fired in Spain, dismissal letter, severance, unfair dismissal; me han despedido, carta de despido, finiquito, despido improcedente
savia-skill-labour-conflict-resolver: conflict between colleagues, argument in the team, mediation; conflicto entre compañeros, discusión en el equipo, mediación
savia-skill-labour-convention-analyzer: collective agreement, overtime, holidays by agreement; convenio colectivo, horas extra, vacaciones según convenio

# law/privacy
spanish-law-proteccion-datos-brecha: data leak, personal data breach, notify the data protection authority; fuga de datos, brecha de datos personales, avisar a la aepd
spanish-law-privacidad-eipd: impact assessment, data protection, gdpr; evaluación de impacto, protección de datos, rgpd

# law/ai
apply-eu-ai-act: ai act, ai regulation, high-risk system, is my chatbot legal; ai act, reglamento de ia, sistema de alto riesgo, es legal mi chatbot

# law/property
spanish-law-inmobiliario-arrendamiento: rental contract in Spain, landlord, tenant, deposit, eviction; alquiler, casero, inquilino, fianza, desahucio
spanish-law-inmobiliario-compraventa: buy a house in Spain, deposit contract, mortgage, notary; comprar una casa, arras, hipoteca, notaría

# law/family
spanish-law-familia-convenio: divorce, custody, custody agreement; divorcio, custodia, convenio regulador

# law/consumer
spanish-law-consumo-condiciones-generales: claim against a company, refund, unfair clause; reclamar a una empresa, devolución, cláusula abusiva

# law/intellectual
spanish-law-propiedad-intelectual-busqueda-marca: register a trademark, registered name, patent; registrar marca, nombre registrado, patente

# law/tax
openaccountants-es-income-tax: spanish income tax return, irpf; declaración de la renta, irpf
openaccountants-es-vat-return: spanish vat, quarterly vat, modelo 303; iva, modelo 303, iva trimestral
openaccountants-es-autonomous-worker: self-employed in Spain, register as self-employed; soy autónomo, cuota de autónomos, darme de alta
openaccountants-spain-payroll: spanish payroll, social security, net salary; nómina, seguridad social, sueldo neto

# people/hiring
hr-job-description: job offer, job description; oferta de empleo, descripción de puesto

# people/management
manage-people: interview, hire, performance review, give feedback, onboarding, demotivated team; entrevista, contratar, evaluación de desempeño, dar feedback, incorporación, equipo desmotivado

# people/operations
hr-compensation-benefits: salaries, salary band, benefits; sueldos, banda salarial, beneficios

# people/psychology
apply-evidence-based-psychology: procrastination, habit, motivation, hard to focus, study better, public speaking, bias; procrastinar, hábito, motivación, me cuesta concentrarme, estudiar mejor, hablar en público, sesgo
declared-attention: too many notifications, interruptions, disconnect; demasiadas notificaciones, interrupciones, desconexión

# education/design
prepare-teaching-material: lesson plan, prepare a class, course, exercises for students, workshop, explain to children; unidad didáctica, preparar clase, curso, ejercicios para alumnos, taller, explicar a niños

# education/assessment
education-retrieval-practice-generator: review questions, prepare an exam, self-assessment, flashcards; preguntas de repaso, preparar examen, autoevaluación, flashcards
education-criterion-referenced-rubric-generator: rubric, grading criteria, grade assignments; rúbrica, criterios de evaluación, corregir trabajos

# education/platforms
integrate-digital-learning: moodle, scorm, course platform, lti, h5p, accessible course; moodle, scorm, plataforma de cursos, lti, h5p, curso accesible

# science/mathematics
solve-mathematics: equation, prove, theorem, integral, maths problem, optimisation, probability; ecuación, demostrar, teorema, integral, problema de matemáticas, optimización, probabilidad

# science/method
preregister-experiments: design an experiment, hypothesis, sample size, is it significant; diseñar un experimento, hipótesis, tamaño de muestra, es significativo

# science/literature
deepmind-pubmed-database: medical papers, pubmed, studies on a disease; artículos médicos, pubmed, estudios sobre una enfermedad
deepmind-literature-search-arxiv: papers, arxiv, scientific papers; papers, arxiv, artículos científicos
k-dense-literature-review: literature review, systematic review; revisión bibliográfica, revisión sistemática

# science/biology
k-dense-scanpy: single cell, scrna; célula única, single cell, scrna
deepmind-alphafold-database-fetch-and-analyze: protein structure, folding, alphafold; estructura de una proteína, plegamiento, alphafold

# science/chemistry
deepmind-pubchem-database: chemical compound, molecule, chemical properties; compuesto químico, molécula, propiedades químicas

# science/earth
model-water-and-crops: water my garden, vegetable garden, irrigation, crop, drought, evapotranspiration; regar, huerta, riego, cultivo, sequía, evapotranspiración

# engineering/electronics
design-electronic-circuit: circuit, schematic, pcb, sensor, resistor, board, arduino; circuito, esquema electrónico, pcb, sensor, resistencia, placa, arduino
kistack-kicad-schematic: kicad; kicad

# engineering/embedded
build-reproducible-firmware: firmware, compile for a microcontroller, zephyr; firmware, compilar para microcontrolador, zephyr
verify-fpga: fpga, verilog, vhdl; fpga, verilog, vhdl
esp32-build-and-sdkconfig: esp32, esp-idf; esp32, esp-idf

# engineering/electrical
design-electrical-installation: breaker trips, electrical panel, socket, spark, rewiring, car charger; salta el diferencial, cuadro eléctrico, enchufe, chispazo, automático, reforma eléctrica, cargador del coche

# engineering/energy
simulate-grid-and-solar: solar panels, roof, self-consumption, how much would it produce, battery, load flow; placas solares, tejado, autoconsumo, cuánto produciría, batería, flujo de cargas
measure-energy-savings: energy savings, electricity bill, carbon footprint, emissions, efficiency; ahorro de energía, factura de la luz, huella de carbono, emisiones, eficiencia

# engineering/mechanical
cli-anything-freecad: part to print, 3d printing, cad, drawing of a part; pieza para imprimir, impresión 3d, cad, plano de una pieza

# engineering/robotics
program-robots: robot, ros2, robotic arm, node does not receive messages, mujoco simulation, drone; robot, ros2, brazo robótico, no recibe los mensajes, simulación mujoco, dron

# engineering/simulation
acquire-signals-and-telemetry: read sensors, opc ua, modbus, plant data, telemetry, mqtt; leer sensores, opc ua, modbus, datos de planta, telemetría, mqtt

# life/emergencies
first-aid: fainted, unconscious, not waking up, not breathing, choking, heavy bleeding, wound, burn, heart attack, stroke, seizure, poisoning, hit on the head, severe allergy, drowned, electrocuted; desmayo, desmayado, no despierta, no respira, atragantamiento, sangra mucho, herida, quemadura, infarto, ictus, convulsión, intoxicación, golpe en la cabeza, alergia grave, veneno, ahogado, electrocutado
prepare-and-survive: emergency bag, 72 hour kit, blackout, flood, earthquake, fire, lost in the mountains, drinking water, evacuate, storm; mochila de emergencia, kit de 72 horas, apagón, inundación, terremoto, incendio, perdido en el monte, agua potable, evacuar, tormenta

# life/home
home-assistant-best-practices: home automation, home lights, home assistant, smart home; domótica, luces de casa, home assistant, casa inteligente
