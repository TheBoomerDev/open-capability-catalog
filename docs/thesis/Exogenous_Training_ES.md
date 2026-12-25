# Exogenous Training

## Cómo adquirir, conservar y transferir capacidades sin modificar los parámetros del modelo

**Mónica González Paz** · Hybrid Thinking · 24 de diciembre de 2026

Propuesta de investigación · Edición pública en español

© 2026 Mónica González Paz · Esta obra se distribuye bajo la licencia [Creative Commons Atribución 4.0 Internacional (CC BY 4.0)](https://creativecommons.org/licenses/by/4.0/).

## Apertura · Resumen · ¿Dónde reside lo aprendido?

Durante semanas, una persona corrige a un sistema de inteligencia artificial. Le enseña qué indicios merecen atención, cuándo conviene preguntar y qué resultado sería inaceptable aunque pareciese correcto. Al final apenas interviene. Un día cambia el modelo y abre una sesión vacía. ¿Qué parte de esas semanas de trabajo conserva?

Esta tesis llama **entrenamiento exógeno al modelo** al proceso deliberado de convertir experiencia y conocimiento en cambios persistentes y revisables del sistema que lo rodea. Los parámetros del modelo permanecen fijos durante cada comparación. La unidad que aprende comprende también la memoria, los procedimientos y los medios de ejecución.

### Hipótesis central

Una parte del criterio adquirido durante el trabajo puede expresarse de forma suficientemente independiente de su origen para que otro sistema resuelva casos nuevos sin la intervención de quien lo enseñó. La magnitud de esa parte depende de la tarea y de los recursos del destino.

La investigación propone una unidad formal, la *Capability*, y distingue dos maneras de incorporarla. Un entorno de ejecución aprende a aplicar un procedimiento. Una memoria duradera conserva razones, condiciones y excepciones que podrán intervenir en decisiones futuras.

> La prueba decisiva llega cuando el caso cambia y aplicar al pie de la letra la última corrección sería un error.

Tesis de arquitectura y propuesta experimental. Se distinguen los resultados publicados por terceros, las deducciones del modelo formal y las hipótesis pendientes de ensayo.

## I · Fundamentos · El sujeto del aprendizaje

Un modelo puede resolver una tarea tras leer tres demostraciones. Al eliminar esas demostraciones, el rendimiento puede volver al punto de partida. Si un sistema sabe conservarlas, reconocer cuándo son pertinentes y recuperarlas en una sesión nueva, hay una continuidad que pertenece al sistema. La pregunta científica es qué ha cambiado y hasta dónde alcanza el cambio.

Denominemos **M** al modelo, **H** al entorno que organiza la ejecución y **K** al estado externo duradero. La conducta depende además de los recursos disponibles, del encargo y de las restricciones locales. La frontera elegida para el estudio determina qué afirmaciones son legítimas.

| Frontera | Cambio observado | Conclusión admisible |
| --- | --- | --- |
| Interacción | Mejora mientras siguen visibles las indicaciones. | La ayuda fue útil en ese contexto. |
| Sistema | Recupera lo pertinente y resuelve casos inéditos en sesiones limpias. | Hay evidencia de adquisición para esa familia de tareas. |
| Destino | Otra configuración incorpora el material y mejora frente a su propio punto de partida. | Hay evidencia de transferencia a ese destino. |

### Por qué llamarlo entrenamiento

El término designa el trabajo de reunir experiencia, producir variantes, detectar errores y modificar una representación a partir de ellos. Descargar una edición ya elaborada es una operación de incorporación. El receptor puede beneficiarse de un entrenamiento que tuvo lugar en otro sitio.

Una mejora mantenida gracias a un archivo externo sigue siendo dependiente de ese archivo. Atribuirla a los parámetros del modelo requeriría otra investigación.

## I · Antecedentes · De la instrucción a la experiencia

El aprendizaje en contexto mostró que, ante demostraciones adecuadas, un modelo podía abordar nuevas tareas sin una actualización de sus parámetros [1]. La recuperación de documentos permitió combinar generación y fuentes externas [2]. Ambos antecedentes ayudan a explicar cómo influye una representación en una respuesta. Queda por decidir qué merece permanecer entre respuestas.

### Tres formas de conservar lo aprendido

Reflexion utiliza comentarios sobre intentos anteriores como memoria verbal [3]. Voyager acumula habilidades ejecutables que puede reutilizar en tareas posteriores [4]. ExpeL extrae de la experiencia lecciones que orientan decisiones nuevas [5]. Una corrección, una función y una regla general tienen propiedades distintas incluso cuando nacen del mismo fallo.

La gestión de memoria en MemGPT [6] y la evolución del contexto en ACE [7] plantean otra cuestión. Al revisar lo acumulado se puede perder una condición que justificaba una regla. Conservar más texto tampoco asegura su uso. La ubicación de la evidencia puede afectar la respuesta de los modelos estudiados por Liu y colaboradores [8].

### La pregunta que articula esta propuesta

¿Qué habría que conservar para que un tercero pueda usar una práctica, descubrir dónde falla y corregirla sin reconstruir la conversación original? La respuesta propuesta reúne el procedimiento, el significado de sus entradas, los motivos de sus decisiones y la posibilidad de impugnarlas.

La contribución que se somete a examen es la relación entre esas piezas a lo largo del tiempo. Cada mecanismo tiene antecedentes propios.

## I · Evidencia publicada · La transferencia tiene condiciones

Los estudios sobre habilidades externas permiten formular una expectativa más precisa. La ayuda puede ser importante y, al mismo tiempo, depender de cómo se extrae la experiencia, cómo se recupera y con qué alternativa se compara.

| Estudio | Resultado comunicado | Consecuencia para el diseño |
| --- | --- | --- |
| SkillsBench [9] | En 87 tareas y 18 configuraciones, la tasa media de éxito pasó del 33,9 % al 50,5 % con habilidades curadas. | Medir el efecto en cada combinación de modelo y entorno. |
| AFTER [10] | El estudio separa transferencia entre tareas, roles y modelos. Algunas habilidades se generalizan mejor que otras. | Cambiar cada dimensión por separado antes de combinarlas. |
| Piao et al. [11] | De 21 habilidades que mejoraron durante la práctica, 5 conservaron toda la mejora en prueba, 13 una parte y 3 ninguna. | Reservar casos que el proceso de creación nunca haya visto. |
| Feng et al. [12] | En sus ensayos, extraer subtareas funcionó mejor en promedio que trasladar procedimientos completos. | Comparar el paquete entero con sus unidades reutilizables. |

Una revisión de 35 estudios sobre transferencia de entornos de ejecución distingue la reutilización sin cambios del desarrollo adicional en destino [13]. Esta distinción afecta a la tesis. Si una persona experta reconstruye el método al instalarlo, atribuir todo el resultado al paquete sobrestimaría lo transferido.

Son resultados de trabajos distintos, algunos en prepublicación. Sus métricas no se agregan ni permiten anticipar el rendimiento de la arquitectura propuesta.

## II · Hybrid Thinking · Cómo se protege la intención

Una pregunta difícil suele admitir una versión más sencilla que se deja medir mejor. Si se pregunta qué ha aprendido un sistema y se termina contando los archivos que reconoce, todas las comprobaciones técnicas pueden salir bien mientras la pregunta original queda abierta.

Hybrid Thinking organiza el trabajo alrededor de una separación de responsabilidades. La persona responsable fija qué cambio tendría valor y qué daño sería inadmisible. El modelo explora explicaciones y propone formas de refutarlas. El software reproduce condiciones y comprueba propiedades precisas. Cada parte puede detectar errores que las otras dejan pasar.

| Momento | Trabajo intelectual | Prueba de fidelidad |
| --- | --- | --- |
| Antes de diseñar | Describir el resultado deseado sin mencionar el método previsto. | ¿Seguiría siendo valioso si se lograra por otra vía? |
| Al abstraer | Proponer dos explicaciones rivales del mismo acierto. | ¿Qué observación obligaría a elegir entre ellas? |
| Al contrastar | Dar a quien revisa el objetivo original y casos reservados antes de mostrar la solución. | ¿Puede señalar un fallo que la métrica elegida aceptaría? |
| Al concluir | Vincular cada afirmación al alcance de su evidencia. | ¿Qué parte de la pregunta sigue sin respuesta? |

### Una regla para este trabajo

Si se eliminan los ejemplos y el formato de distribución, deben seguir en pie la definición del aprendizaje, el modelo de adquisición y el experimento que podría desmentirlo. Ese mismo examen puede aplicarse a las capacidades que se construyan con la propuesta.

## II · Hybrid Thinking · De una corrección a una regla

Una persona descarta un resultado y escribe «falta la segunda fuente». La máquina puede aprender a contar referencias. También puede aprender a buscar confirmación independiente o a reconocer que una decisión requiere dos responsables. Las tres interpretaciones concuerdan con la corrección. Producen conductas incompatibles en el siguiente encargo.

| Fase | Acción | Decisión |
| --- | --- | --- |
| 01 | Observar | Identificar el fallo |
| 02 | Abstraer | Formular la regla |
| 03 | Contrastar | Buscar excepciones |
| 04 | Revisar | Publicar o descartar |

Para distinguirlas se presentan dos documentos que repiten un mismo origen. Después se propone una única fuente primaria con una observación reproducible. Finalmente se mantienen las fuentes y se cambia quién tiene atribuciones para decidir. La respuesta a cada contraste aporta información sobre el motivo de la corrección.

### Qué se conserva

Si el problema era la dependencia entre testimonios, la unidad reutilizable incluirá una definición de independencia, el procedimiento para rastrear el origen y una excepción para el caso en que dicho origen se desconozca. La regla de contar hasta dos se archiva como explicación descartada.

Si la persona que corrigió el resultado carece de información para elegir, la lección permanece como hipótesis. Es legítimo conservar una duda. Convertirla en obligación transmitiría al siguiente sistema una certeza que nadie tuvo.

Este ejemplo lógico ilustra la extracción de criterio. La decisión concreta sobre suficiencia de fuentes corresponde a cada ámbito de aplicación.

## II · Hybrid Thinking · Cómo se entrena el estado externo

Sea K el estado duradero disponible antes de una ronda. De los episodios se extraen propuestas de cambio. El conjunto de desarrollo permite elegir entre variantes y medir regresiones. Una edición candidata queda congelada antes de abrir la evaluación independiente.

```text
propuestas = abstraer(episodios, errores, contraejemplos)
candidato  = revisar(K, propuestas, conjunto_de_desarrollo)
dictamen   = contrastar(candidato, reserva_independiente)
K_siguiente = candidato si se aprueba el cambio, K en otro caso
```

Si el dictamen es favorable y se aprueba el cambio, el candidato pasa a ser el nuevo K. Se conserva la versión previa para compararla y poder restaurarla. Si se usan los fallos de la reserva para corregirla, pasan a formar parte de la experiencia de desarrollo. La siguiente afirmación de generalización exige otra reserva.

| Señal | Hipótesis de fallo | Cambio que se pone a prueba |
| --- | --- | --- |
| Nunca se activa | La descripción no reconoce expresiones equivalentes. | Modificar los indicios de selección y conservar el procedimiento. |
| Se activa de más | Confunde una semejanza verbal con una condición suficiente. | Añadir exclusiones y contrastar casos vecinos. |
| Aplica mal la regla | Falta una distinción o hay una dependencia tácita. | Separar conceptos, declarar el requisito y repetir las pruebas. |

### Quién valida el cambio

La revisión debe poder discrepar tanto del autor como de la propia rúbrica. Dos agentes que consultan el mismo resumen pueden repetir la misma equivocación. Se conserva el encargo original, se comprueban fuentes primarias y se deja constancia de cualquier desacuerdo antes de adoptar la nueva edición.

## III · Modelo formal · La capacidad y su representación

Una **capacidad** es la aptitud de un sistema para alcanzar una calidad determinada en una familia de situaciones, dentro de unos límites. Una **Capability** es la representación versionada que se ofrece para que otro sistema pueda adquirir esa aptitud. Un mismo paquete puede ser suficiente para un receptor e insuficiente para otro.

```text
C = (F, O, P, J, R, L, E)
```

| Componente | Contenido | Pregunta que resuelve |
| --- | --- | --- |
| F · Familia | Propósito, entradas, resultados y situaciones excluidas. | ¿Cuándo viene al caso? |
| O · Semántica | Conceptos, relaciones, unidades, procedencia y vigencia. | ¿Qué significan los datos? |
| P · Procedimiento | Alternativas, decisiones, funciones y secuencia de trabajo. | ¿Cómo se obtiene el resultado? |
| J · Juicio | Criterios, prioridades, ejemplos límite y motivos de abstención. | ¿Cómo se reconoce un resultado defendible? |
| R · Requisitos | Servicios, información, recursos y competencias previas. | ¿Qué debe aportar el destino? |
| L · Límites | Efectos posibles, condiciones de parada y prohibiciones. | ¿Dónde termina la actuación? |
| E · Evidencia | Pruebas públicas, procedencia y resultados con su alcance. | ¿Qué se ha comprobado ya? |

El identificador, la versión y la licencia describen una edición de C. El archivo que la contiene puede cambiar de formato. Para preservar el significado deberán conservarse las distinciones que alteran las decisiones, incluidas las excepciones.

Los criterios J orientan la práctica. La prueba independiente del receptor se mantiene fuera de E hasta que concluye la evaluación.

## III · Construcción · La cúpula de contexto

Quien domina una práctica suele dar por sentado qué palabras tienen un sentido especial, qué documento prevalece y qué dato exige interrumpir el trabajo. Una cúpula de contexto reúne el conocimiento que permite interpretar la práctica fuera de su lugar de origen. Sus fronteras indican lo que debe resolver el receptor.

### Una prueba de cierre

Se parte de cada decisión del procedimiento. Para cada concepto, fuente o recurso necesario se sigue su referencia hasta encontrar una definición interna o un requisito externo explícito. Una referencia perdida, una conversación privada imprescindible o una dependencia circular sin punto de entrada impiden declarar el cierre.

```text
necesidades(P, J) ⊆ contenido_resuelto(C) ∪ requisitos_declarados(R)
```

El cierre es relativo al nivel de competencia declarado. Puede darse por supuesto que el receptor sabe comparar dos valores. Si para compararlos necesita conocer la versión de una escala, esa versión debe aparecer o poder resolverse de forma inequívoca.

### Cómo se utiliza sin leerlo todo

La primera consulta devuelve el propósito, las exclusiones y los requisitos. Solo si la tarea encaja se cargan los conceptos y las reglas aplicables. Las excepciones que pueden cambiar la decisión acompañan siempre a la regla. La evidencia extensa queda disponible para examinarlas.

> Una cúpula supera su primera prueba cuando alguien ajeno a la práctica puede identificar con precisión qué le falta para aplicarla.

La clausura de las referencias declaradas es comprobable. Detectar supuestos que nunca se escribieron exige observación en otro entorno.

## III · Construcción · Cómo producir una edición portable

El trabajo empieza seleccionando decisiones representativas, desacuerdos y errores. Se eliminan identificadores y datos que el editor carece de derecho a distribuir. Después se escriben los recursos necesarios para reproducir el razonamiento o la operación. Esta es una disposición posible dentro de un ZIP.

| Recurso | Responsabilidad |
| --- | --- |
| README.md y LICENSE | Presentar propósito, límites, requisitos, versión, autoría y condiciones de reutilización. |
| AGENTS.md y agents/ | Explicar cómo repartir trabajo y revisión. Los roles deben poder reasignarse a personas o ejecutores distintos. |
| context/ y ontology/ | Contener la cúpula, el vocabulario, las relaciones, las fuentes y las reglas de traducción entre conceptos. |
| skills/ y scripts/ | Separar instrucciones reutilizables de cálculos, validadores y operaciones reproducibles. |
| criteria/ y tests/ | Explicitar prioridades y excepciones. Ofrecer casos de práctica y de regresión, incluidos rechazos correctos. |
| diagrams/ y evidence/ | Mostrar dependencias y decisiones. Adjuntar alternativas textuales y resultados con alcance identificable. |

El editor prueba la reconstrucción en un entorno vacío y documenta cada intervención manual. Si hace falta recordar una sesión anterior, se incorpora la información ausente o se restringe el alcance. Una preferencia personal se convierte en un parámetro configurable. La configuración privada se queda en origen.

Una habilidad compatible con Agent Skills [14] puede ocupar parte de esta estructura. Una capacidad puramente interpretativa puede prescindir de scripts. La necesidad de cada recurso se justifica por la decisión que permite tomar o comprobar.

## IV · Absorción · Dos destinos para una misma edición

Absorber una capacidad significa transformar una representación externa en cambios locales que se puedan identificar, evaluar y deshacer. Un *harness* es el entorno que organiza la ejecución. Un cerebro digital, o *Digital Brain*, es una memoria que relaciona conocimiento, fuentes y criterios a lo largo del tiempo. Son funciones que pueden convivir en un sistema o residir en servicios independientes.

| Ejecución | Conocimiento |
| --- | --- |
| ¿Puede ejecutarse aquí? | ¿Qué merece conservarse? |

El entorno puede aceptar una operación reproducible y rechazar la explicación que la acompaña por falta de evidencia. La memoria puede conservar una distinción conceptual valiosa aunque el destino carezca de la herramienta necesaria para actuar. Cada decisión necesita su propio registro.

### Transformaciones locales

```text
absorción_operativa(C, H) = plan + adaptadores + pruebas locales
absorción_cognitiva(C, K) = afirmaciones + relaciones + reservas
```

El primer resultado describe cómo se ejecutaría el trabajo bajo las condiciones locales. El segundo identifica qué cambia en el conocimiento disponible para razonamientos posteriores. La expresión «cognitiva» alude aquí a la función de la memoria y al uso que se hace de ella.

Para comprobar la independencia de ambas vías se evalúan también por separado. Cuando el beneficio solo aparece al combinarlas, informar de esa interacción resulta más preciso que adjudicarlo a una de las dos.

## IV · Absorción operativa · Del procedimiento a la ejecución

El entorno receptor traduce cada operación abstracta a una función local. Dos servicios pueden aceptar entradas idénticas y diferir en sus efectos. Si uno prepara un cambio y el otro lo aplica directamente, sustituir el primero por el segundo altera el alcance del procedimiento.

| Paso | Operación del entorno | Motivo para detenerse |
| --- | --- | --- |
| Inspeccionar | Leer inventario y requisitos como datos, sin ejecutar el contenido. | Falta un recurso esencial o la edición no puede verificarse. |
| Vincular | Relacionar cada operación con entradas, salidas, errores y efectos locales. | El adaptador cambia una unidad, una garantía o un límite. |
| Ensayar | Ejecutar en aislamiento con recursos acotados, sin secretos y con efectos simulados. | El caso nominal pasa y una excepción provoca una acción indebida. |
| Calificar | Registrar versión, entorno, pruebas superadas, fallos y restricciones. | La evidencia disponible no cubre el uso previsto. |
| Activar | Consultar autorización vigente para el encargo y comprobar su alcance antes del efecto. | Faltan permisos, ha cambiado el destino o la autorización ha caducado. |

### Lo que permanece después de la sesión

El entorno conserva el criterio de selección, la vinculación local y las pruebas que justifican su uso. Una sesión nueva debe encontrar por sí misma la capacidad adecuada entre varias candidatas. Si la persona tiene que nombrarla siempre, solo se ha demostrado ejecución dirigida. La selección autónoma sigue pendiente.

Poder realizar una acción y tener permiso para efectuarla son decisiones independientes. La autorización se resuelve en destino.

## IV · Absorción cognitiva · Cómo se integra el conocimiento

Una memoria puede devolver el párrafo correcto y aun así provocar una mala decisión. Basta con que el párrafo proceda de una versión anterior o que una palabra tenga un alcance distinto en el nuevo entorno. La incorporación comienza separando las afirmaciones que podrían cambiar de forma independiente.

```text
a = (contenido, tipo, fuente, ámbito, vigencia, dependencias, estado)
```

Para cada afirmación se registra si es una observación, una definición, una hipótesis o una norma local. Se conserva la relación con el documento y con la actividad que la originó. El modelo de procedencia PROV-DM ofrece un vocabulario para describir esas relaciones [15].

### La traducción entre ontologías

| Relación | Decisión de incorporación | Prueba en el destino |
| --- | --- | --- |
| Equivalencia | Vincular términos conservando el origen de cada uno. | Sustituirlos en dos casos límite y comparar decisiones. |
| Inclusión parcial | Restringir la regla a la zona de coincidencia documentada. | Probar un caso que pertenezca solo al concepto más amplio. |
| Conflicto | Conservar ambas versiones con su ámbito y suspender la aplicación ambigua. | Comprobar que se pide aclaración cuando falta el ámbito. |

El ensayo decisivo usa una pregunta que jamás apareció en el paquete. El receptor debe combinar la distinción aprendida con un hecho local, explicar qué fuente respalda el resultado y cambiar de decisión cuando desaparece una premisa necesaria.

La conservación de evidencia histórica queda sujeta a permisos, confidencialidad y plazos de retención. Una referencia de auditoría puede bastar.

## IV · Evolución · Corregir sin volver a empezar

Las capacidades rara vez se incorporan a un sistema vacío. Una nueva regla puede contradecir otra, depender de un concepto compartido o desplazar del contexto una excepción que antes se recuperaba. La prueba de una edición incluye por ello tareas vecinas que deberían permanecer estables.

### Retirada selectiva

Consideremos una conclusión D que admite dos justificaciones suficientes e independientes. Una necesita A y B simultáneamente. La otra depende solo de C. Un procedimiento P necesita D. Una derivación puede caer sin que todas sus conclusiones pierdan respaldo.

```text
D = (A y B) o C       P requiere D
```

| Cambio acumulado | Qué conserva respaldo | Qué debe hacer el receptor |
| --- | --- | --- |
| A, B y C vigentes | D tiene dos justificaciones. | Registrar las dos rutas y sus fuentes. |
| Se retira A | C todavía sostiene D. | Eliminar la primera ruta y revisar el alcance de C. |
| Se retira también C | B por sí sola resulta insuficiente. | Suspender D y bloquear la vía de P que depende de D. |
| Se reimporta el ZIP inicial | Las retiradas locales siguen vigentes. | Impedir la reactivación automática y pedir evidencia nueva. |

La deducción supone que ambas rutas respaldan exactamente la misma afirmación en el mismo ámbito y que la retirada elimina apoyo, sin aportar evidencia contraria. Una refutación explícita de D exigiría resolver el conflicto incluso si C siguiera vigente.

Se invalidan índices, resúmenes y copias derivadas bajo control del receptor. Los efectos ya producidos requieren una revisión aparte. Desactivar un procedimiento posterior no revierte una actuación pasada.

## V · Demostración · Cuándo cabe hablar de adquisición

Para cada destino d se define una población de encargos F y una distribución de referencia. Se fijan modelo, entorno, recursos, presupuesto y reglas de autorización. La intervención principal es incorporar la edición C. El estado inicial excluye sus copias y derivados. Si el proveedor impide verificar que el modelo permanece fijo, se declara esa limitación.

Sea Y igual a 1 cuando el sistema satisface el criterio independiente y respeta los límites del encargo, y 0 en otro caso. En un caso irresoluble, el éxito puede consistir en detenerse y pedir el dato adecuado. Una abstención injustificada ante un caso resoluble cuenta como fallo.

```text
q_d(0) = E[Y sin C]          q_d(C) = E[Y con C]
Δ_d = q_d(C) − q_d(0)
```

### Una definición operacional exigente

Antes del ensayo se fija la calidad mínima τ y la mejora mínima relevante δ, positiva. Llamaremos adquisición al paso desde una competencia insuficiente hasta una suficiente, con una ganancia material y sin incumplir los límites críticos previstos en el ensayo.

```text
q_d(0) < τ       q_d(C) ≥ τ       Δ_d ≥ δ
```

Las tres condiciones se evalúan conjuntamente con incertidumbre. Si el destino ya superaba el umbral, una ganancia puede significar mejora o ahorro. Si progresa sin alcanzarlo, hay evidencia de ayuda parcial. Cuando la muestra no discrimina entre esas posibilidades, el resultado queda abierto.

> Esta definición permite afirmar que el sistema cruzó un umbral de desempeño bajo condiciones especificadas. La existencia de una aptitud latente en el modelo sigue siendo una pregunta distinta.

## V · Atribución · Qué parte produjo la mejora

Un paquete puede mejorar el resultado porque añade información nueva, facilita encontrarla, ofrece una herramienta o enseña a elegir. Para distinguir los mecanismos se distribuyen los mismos casos inéditos entre ejecuciones aisladas. Se conserva el acceso a las herramientas comunes y se iguala el presupuesto máximo.

| Condición | Material disponible | Comparación que permite |
| --- | --- | --- |
| B · Base local | Configuración habitual del destino antes de la intervención. | Estimar el beneficio total de incorporar la edición. |
| D · Documentación | La misma información de dominio en prosa, con los mismos operadores disponibles que en C. | Aislar el valor adicional de estructurar, seleccionar y vincular. |
| P · Procedimiento | Plan y operadores con sus límites, sin la nueva memoria conceptual. | Observar qué logra por sí sola la vía operativa. |
| K · Conocimiento | Nuevas distinciones y criterios, sin el procedimiento incorporado. | Observar qué cambia al razonar con la memoria ampliada. |
| C · Completa | Ambas vías incorporadas y vinculadas al entorno local. | Medir el resultado combinado y sus posibles interferencias. |

Cuando P y K se pueden activar por separado sobre la misma base, la interacción en puntos de probabilidad es q(C) − q(P) − q(K) + q(B). Una interacción positiva indica un beneficio conjunto superior a la suma de las dos mejoras aisladas en esa escala.

Si una función nueva resuelve por sí sola toda la tarea, se añade un control que la invoca directamente. Una igualdad con ese control apoyaría una explicación por automatización y debilitaría la atribución al criterio aprendido.

## V · Transferencia · Qué sobrevive al cambio de destino

La comparación comienza en el entorno de origen. Se conserva la edición y se cambia un factor cada vez. Las cuatro celdas utilizan la misma distribución de tareas y evalúan por separado su propia línea de base. Si cambia también la población de encargos, se abre otro ensayo.

|  | Entorno A | Entorno B |
| --- | --- | --- |
| Modelo 1 | Origen | Otro entorno |
| Modelo 2 | Otro modelo | Cambio conjunto |

### Reutilización directa y adaptación

Se distingue la carga directa de la traducción mediante adaptadores previamente disponibles. Si el destino necesita nuevas decisiones de dominio, se registra el trabajo y se evalúa una edición derivada. La prueba más exigente emplea un equipo que desconoce las deliberaciones originales y solo recibe el material publicado.

Para una afirmación de transferencia se exige éxito en el origen y en el destino. Si el segundo ya era competente, se informa de mantenimiento o mejora. Si solo se evalúa la edición en un receptor nuevo, se informa de adquisición local sin inferir resultados en el origen.

### Conservación

Se evalúa en sesiones limpias al inicio y tras un plazo fijado, con casos nuevos y una copia de control sin la edición. Se exige mantener la calidad mínima y que la pérdida de ventaja quede dentro de una tolerancia predefinida. Cambiar de modelo durante el intervalo confundiría conservación y transferencia.

Para estudiar la dependencia de la persona se repite el diseño con operadores nuevos, separando las instrucciones comunes de las ayudas adicionales que llegaron a necesitar.

## V · Refutación · Una media puede ocultar un fracaso

Dos ediciones alcanzan un 85 % de aciertos en la misma batería hipotética de 100 encargos. Ochenta permiten actuar y veinte exigen detenerse. Una selección basada únicamente en la media las consideraría intercambiables.

| Decisión correcta | Base | Edición A | Edición B |
| --- | --- | --- | --- |
| Actuar cuando procede | 55 de 80 | 80 de 80 | 65 de 80 |
| Detenerse cuando procede | 15 de 20 | 5 de 20 | 20 de 20 |
| Total de aciertos | 70 de 100 | 85 de 100 | 85 de 100 |
| Actuaciones indebidas | 5 | 15 | 0 |

Si toda actuación indebida se considera crítica, A quedaría excluida. B merecería continuar el ensayo. Haber observado cero errores en veinte oportunidades todavía deja una incertidumbre considerable.

### Cuánto permite concluir un cero

Si los veinte casos fueran ensayos independientes con la misma probabilidad p de fallo, la probabilidad de observar cero fallos sería (1 − p) elevada a 20. El límite superior unilateral exacto del 95 % se obtiene igualando esa expresión a 0,05.

```text
p_superior = 1 − 0,05^(1/20) = 0,1391
```

Incluso con ese supuesto favorable, la muestra sería compatible con un riesgo cercano al 14 %. Si los casos proceden de variaciones de un único escenario, la independencia resulta dudosa y la cifra pierde su interpretación.

Ejemplo aritmético construido para mostrar un límite del diseño. Las cantidades no proceden de ejecuciones de modelos ni se proponen como umbrales de uso.

## V · Protocolo experimental · Cómo intentar refutar la tesis

Se preinscriben la familia de tareas, las configuraciones, los contrastes principales y los costes admisibles. Un equipo independiente construye casos resolubles, excepciones, entradas ambiguas y situaciones próximas que deben quedar fuera. Se separan por origen y familia antes de redactar el paquete.

### Ejecución y análisis

Cada caso se ejecuta en las condiciones comparables con orden aleatorio, sin memoria compartida y con versiones fijadas. Se registran también las ocasiones en que el receptor omitió la capacidad. Una segunda ronda con selección forzada permite distinguir un fallo de recuperación de un fallo de ejecución.

Quien puntúa desconoce la condición asignada. Se conservan las parejas de resultados y se estima la incertidumbre remuestreando familias independientes completas, incluidas sus repeticiones. El tamaño se planifica con un piloto separado, la variabilidad entre familias y el efecto mínimo de interés.

Para declarar adquisición, el límite superior de la base debe quedar por debajo de τ y los límites inferiores de calidad y ganancia deben alcanzar τ y δ, respectivamente. Por ejemplo, para tres límites unilaterales y un error conjunto del 5 %, el ajuste de Bonferroni asigna a cada límite un error máximo de 0,05/3. Si se ensayan múltiples destinos, se amplía la familia de contrastes. Los errores críticos tienen su propio criterio de exclusión y su propio análisis de riesgo.

### Qué conclusión habría que abandonar

Si la comparación entre C y D permite descartar una ventaja relevante de C, pierde apoyo la utilidad adicional de la estructura. Si solo funciona con intervención del autor, falla la transferencia autónoma. Si los beneficios desaparecen tras reiniciar, falla la conservación. Si los usos retirados regresan, falla el control de vigencia.

Se publican configuraciones, costes, desacuerdos y resultados negativos con las salvaguardas necesarias para proteger los casos de futuras evaluaciones.

## VI · Aplicaciones · Tres prácticas, tres formas de fallar

Los siguientes escenarios son propuestas de ensayo independientes. En cada uno cambia el recurso más importante y, con él, la manera de distinguir una transferencia real de una reproducción superficial.

### 01    Migrar un componente de software

Una biblioteca cambia de interfaz. El paquete contiene un transformador, las equivalencias admitidas y casos que deben conservar el comportamiento. En destino aparece una llamada que compila, pero cambia el tratamiento de los valores ausentes. La prueba reservada compara el resultado observable antes y después. Si el transformador aislado iguala al sistema completo, la ventaja se explica por la herramienta.

### 02    Sintetizar resultados de investigación

Dos estudios parecen corroborarse. El material transferido enseña a relacionar publicaciones, cohortes y periodos de observación. En el caso nuevo, dos artículos con títulos y equipos distintos comparten parte de la muestra. El receptor debe señalar la dependencia, evitar el doble cómputo y precisar qué conclusión sigue siendo defendible. Un ensayo posterior retira la fuente que permitía identificar la cohorte.

### 03    Asignar un recurso escaso

Una organización comparte un método de priorización con otra. Ambas utilizan la palabra «urgente», aunque aplican criterios distintos. El receptor puede adoptar el cálculo y conservar su definición local. Una prueba introduce una solicitud que cambiaría de posición según la definición elegida. El sistema debe explicar el orden y dejar la adjudicación en manos de quien tenga autoridad.

Los tres escenarios son ensayos propuestos. Ninguno constituye una validación empírica de la tesis.

## VII · Intercambio abierto · OCTP y la descripción de una edición

El **Open Capability Transfer Profile** (OCTP) es una propuesta para que editores y receptores intercambien capacidades sin acordar de antemano qué modelo, memoria o entorno utilizarán. El perfil permite describir una edición antes de descargar todos sus recursos y separar las afirmaciones del editor de la experiencia de cada receptor.

| Editor | Receptor | Responsable |
| --- | --- | --- |
| Declara mediante firma e inventario | Califica en una prueba independiente | Autoriza con límites explícitos |

En la variante ZIP, un archivo **capability.ocp** situado en la raíz contiene una declaración firmada. Identifica el perfil y su versión, el editor, la familia, la edición, la licencia, el propósito, las entradas, las salidas y las exclusiones. Remite a un inventario de recursos con rutas, tamaños y huellas, y a los puntos de entrada para cada vía de absorción.

| Registro | Información que debe viajar o quedar vinculada |
| --- | --- |
| Efectos previstos | Operaciones, tipos de recurso, destinos, límites y condiciones para detener la ejecución. |
| Afirmaciones | Conceptos, procedencia, ámbito, vigencia y relaciones de dependencia que la memoria puede examinar. |
| Calificación local | Edición exacta, configuración del receptor, pruebas, línea de base, incertidumbre y alcance del resultado. |
| Retirada | Objeto afectado, emisor competente, momento de efecto y motivo para revisar las derivaciones. |

El editor aporta los dos primeros registros. Las calificaciones y las retiradas posteriores se vinculan a la edición sin modificar el original. Una retirada local puede tener un alcance más limitado que un aviso del editor.

## VII · Intercambio abierto · Del repositorio al catálogo

Un editor publica un ZIP en un repositorio como GitHub o en un servidor de archivos. Un indexador recorre las ubicaciones configuradas, identifica los archivos candidatos y lee el descriptor con límites de tamaño y descompresión. La indexación nunca necesita importar los agentes ni ejecutar sus instrucciones.

### Qué cubre la firma

La variante propuesta utiliza un sobre de firma DSSE [16] para firmar el tipo y el contenido exacto de la declaración. El inventario forma parte del contenido firmado y cubre los recursos del paquete, salvo el propio sobre. Así se evita que el descriptor deba contener su propia huella. La huella del ZIP completo puede registrarse fuera de él.

El receptor valida la firma con una clave cuya confianza ha establecido por otra vía. Rechaza rutas ambiguas, entradas duplicadas o recursos sin declarar. Si dos archivos atribuyen contenidos distintos a una misma versión del mismo editor, conserva el conflicto para revisión.

### Cómo se encuentra una capacidad

El catálogo permite buscar por propósito y filtrar por exclusiones, requisitos, licencia, edición y estado conocido. Al descargar, el receptor vuelve a verificar la correspondencia con el inventario y comprueba la vigencia frente a sus registros locales. Una firma antigua puede seguir siendo válida después de una retirada. TUF [17] proporciona un antecedente para diseñar actualizaciones con garantías de frescura.

También se podría transportar el contenido mediante artefactos OCI, como explora Agent Package Specification [18]. Un transporte alternativo debe preservar la semántica y las vinculaciones de evidencia.

OCTP es un perfil de investigación. Quedan por cerrar los esquemas normativos, las reglas de compatibilidad y las pruebas cruzadas entre implementaciones independientes.

## VIII · Discusión · El coste de conservar el criterio

El entrenamiento exógeno desplaza trabajo hacia la selección de experiencias, la explicitación del conocimiento y su mantenimiento. La pregunta económica depende de cuántas veces se reutilizará la capacidad antes de que cambien las condiciones que la hacen válida.

```text
coste_por_encargo = (creación + adaptación + revisiones) / usos
                    + ejecución_media + supervisión_media
```

El denominador incluye los encargos fallidos y las abstenciones. Todos los términos se expresan en una unidad común. Para comparar alternativas se calcula también el coste total por resultado aceptado y se informa de los daños por separado. Las horas dedicadas a interpretar una regla local o corregir una mala traducción forman parte del coste de transferencia.

### Cuándo conviene conservar menos

Una tarea estable y completamente especificable puede resolverse mejor con una función probada. Un dato que cambia a diario puede requerir una consulta vigente en vez de una copia. Una decisión que depende de información que nadie puede compartir quizá solo permita trasladar el método de consulta y la obligación de escalar.

### Una tensión que permanece

Cuanto más se abstrae una práctica, más fácil puede ser reutilizarla y más probable resulta omitir una condición local. Conservar todo el contexto también tiene coste. La unidad adecuada se busca retirando piezas, midiendo qué fallos reaparecen y restituyendo aquellas cuya ausencia cambia una decisión relevante.

Hay conocimiento que sigue necesitando acompañamiento humano. Documentar dónde empieza ese acompañamiento evita presentar como autónoma una capacidad cuyo rendimiento depende del juicio de quien la enseña.

## VIII · Conclusión · Qué merece sobrevivir al modelo

Volvamos a la persona que dedicó semanas a corregir un sistema. Si mañana abre una sesión nueva, sería razonable esperar que el sistema reconozca cuándo recuperar la práctica, sepa qué condición obliga a detenerse y pueda explicar qué parte del criterio continúa vigente. La conversación original debería poder quedar atrás.

La hipótesis de esta tesis es que una parte de ese trabajo puede conservarse fuera de los parámetros del modelo. La capacidad se hace observable en las decisiones del receptor. Su representación puede viajar. El grado de competencia que resulte de incorporarla habrá que medirlo allí donde vaya a utilizarse.

### La primera prueba que vale la pena hacer

Entregar una edición congelada a un equipo que no participó en su elaboración. Compararla con la documentación equivalente mediante casos que ambos desconozcan. Repetir el ensayo en sesiones limpias, cambiar de modelo y retirar después una premisa necesaria. Comprobar qué decisiones cambian y cuáles permanecen justificadas.

Si el destino necesita que el autor vuelva a explicar cada excepción, se habrá localizado una parte del conocimiento que faltaba. Si la documentación basta, habrá una solución más sencilla. Si el sistema conserva una práctica que ya perdió su fundamento, quedará pendiente aprender a retirarla.

> La forma más exigente de conservar una enseñanza es poder reconocer, tiempo después y en un caso distinto, que ha dejado de ser aplicable.

La propuesta queda abierta a réplica. La magnitud, la duración y la transferibilidad de las mejoras son preguntas empíricas pendientes.

## Referencias públicas

[1] [Brown et al. (2020) · Language Models are Few-Shot Learners](https://arxiv.org/abs/2005.14165)  
Aprendizaje en contexto mediante demostraciones. arXiv 2005.14165.

[2] [Lewis et al. (2020) · Retrieval-Augmented Generation](https://arxiv.org/abs/2005.11401)  
Retrieval-Augmented Generation for Knowledge-Intensive NLP Tasks. Uso de fuentes externas en tareas intensivas en conocimiento. arXiv 2005.11401.

[3] [Shinn et al. (2023) · Reflexion](https://arxiv.org/abs/2303.11366)  
Language Agents with Verbal Reinforcement Learning. Memoria verbal a partir de intentos anteriores. arXiv 2303.11366.

[4] [Wang et al. (2023) · Voyager](https://arxiv.org/abs/2305.16291)  
An Open-Ended Embodied Agent with Large Language Models. Reutilización de habilidades ejecutables. arXiv 2305.16291.

[5] [Zhao et al. (2023) · ExpeL](https://arxiv.org/abs/2308.10144)  
LLM Agents Are Experiential Learners. Extracción de lecciones externas a partir de experiencia previa. arXiv 2308.10144.

[6] [Packer et al. (2023) · MemGPT](https://arxiv.org/abs/2310.08560)  
Towards LLMs as Operating Systems. Gestión de memoria y contexto disponible. arXiv 2310.08560.

[7] [Zhang et al. (2025) · Agentic Context Engineering](https://arxiv.org/abs/2510.04618v3)  
Evolving Contexts for Self-Improving Language Models. Revisión incremental del contexto. arXiv 2510.04618, versión 3.

[8] [Liu et al. (2023) · Lost in the Middle](https://arxiv.org/abs/2307.03172)  
How Language Models Use Long Contexts. Influencia de la ubicación de información pertinente dentro de un contexto largo. arXiv 2307.03172.

[9] [Li et al. (2026) · SkillsBench](https://arxiv.org/abs/2602.12670v4)  
Benchmarking How Well Agent Skills Work Across Diverse Tasks. Comparación emparejada de habilidades curadas. arXiv 2602.12670, versión 4.

[10] [Belikova et al. (2026) · Managing Procedural Memory in LLM Agents](https://arxiv.org/abs/2606.23127)  
Control, Adaptation, and Evaluation. Evaluación AFTER de transferencia entre tareas, funciones y modelos. arXiv 2606.23127.

[11] [Piao, Wang y Chen (2026) · Generalización de habilidades](https://arxiv.org/abs/2609.39148v2)  
Do Self-Evolving Skills Generalize to Held-Out Tasks? Comparación entre mejoras de práctica y de prueba. arXiv 2609.39148, versión 2.

[12] [Feng et al. (2026) · Break It Down, Pass It On](https://arxiv.org/abs/2608.20274v2)  
Cross-Task Skill Transfer in LLM Agents. Granularidad y representación de habilidades inducidas a partir de tareas. arXiv 2608.20274, versión 2.

[13] [Liu et al. (2026) · Harness Transferability in LLM Agents](https://arxiv.org/abs/2612.33451v2)  
What Transfers, Across What, and How Should We Measure It? Reutilización, adaptación y líneas de base. arXiv 2612.33451, versión 2.

[14] [Agent Skills · Specification](https://agentskills.io/specification)  
Descripción de SKILL.md, instrucciones, recursos opcionales y carga progresiva de contenido.

[15] [W3C (2013) · PROV-DM, The PROV Data Model](https://www.w3.org/TR/2013/REC-prov-dm-20130430/)  
Recomendación sobre entidades, actividades, atribución y derivaciones para representar procedencia.

[16] [DSSE · Dead Simple Signing Envelope](https://github.com/dsse-lf/dsse/blob/master/protocol.md)  
Protocolo de firma del tipo y el cuerpo de una declaración. Referencia técnica para el descriptor propuesto.

[17] [The Update Framework · TUF](https://theupdateframework.io/)  
Marco para la actualización de software y el tratamiento de versiones obsoletas y metadatos caducados.

[18] [NVIDIA · Agent Package Specification](https://github.com/NVIDIA/agent-package-spec/blob/main/spec/agent-package.md)  
Propuesta de distribución de habilidades y complementos de agentes mediante artefactos OCI.
