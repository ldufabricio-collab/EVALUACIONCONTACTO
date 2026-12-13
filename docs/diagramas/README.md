# Diagramas del sistema

Todos los diagramas están escritos en [Mermaid](https://mermaid.js.org/): **GitHub los dibuja directamente** en esta página.
Cada uno también tiene su imagen PNG (para el documento y la presentación) y su código fuente en [`fuente/`](fuente).

| Diagrama | Unidad | Imagen |
|---|---|---|
| [1. Diagrama de casos de uso](#1-diagrama-de-casos-de-uso) | Unidad 1 · Funcionalidad | [01_casos_de_uso.png](01_casos_de_uso.png) |
| [2. Diagrama de flujo: menú principal](#2-diagrama-de-flujo-menú-principal) | Unidad 2 · Diagrama de flujo | [02_flujo_menu_principal.png](02_flujo_menu_principal.png) |
| [3. Diagrama de flujo: registrar el uso del día](#3-diagrama-de-flujo-registrar-el-uso-del-día) | Unidad 2 y 3 · Condicionales y ciclos | [03_flujo_registrar_uso.png](03_flujo_registrar_uso.png) |
| [4. Diagrama de flujo: índice de bienestar y semáforo](#4-diagrama-de-flujo-índice-de-bienestar-y-semáforo) | Unidad 3 · Estructuras lógicas y repetitivas | [04_flujo_indice_semaforo.png](04_flujo_indice_semaforo.png) |
| [5. Diagrama de flujo: análisis grupal](#5-diagrama-de-flujo-análisis-grupal) | Unidad 4 · Programación funcional | [05_flujo_analisis_grupal.png](05_flujo_analisis_grupal.png) |
| [6. Arquitectura del sistema](#6-arquitectura-del-sistema) | Unidad 1 · Arquitectura de software | [06_arquitectura.png](06_arquitectura.png) |
| [7. Diagrama de clases](#7-diagrama-de-clases) | Diseño de datos | [07_clases.png](07_clases.png) |
| [8. Diagrama de secuencia: registrar el uso del día](#8-diagrama-de-secuencia-registrar-el-uso-del-día) | Diseño de interacción | [08_secuencia_registrar_uso.png](08_secuencia_registrar_uso.png) |

## 1. Diagrama de casos de uso

*Unidad 1 · Funcionalidad*

Muestra **quién** usa el sistema (persona usuaria y analista del grupo) y **qué** puede hacer. Los datos ingresados siempre pasan por una validación (relación «incluye»).

```mermaid
flowchart LR
    persona["Persona usuaria"]:::actor
    analista["Analista del grupo<br/>(equipo o docente)"]:::actor

    subgraph sistema["Sistema Bienestar Digital"]
        direction TB
        cu1(["Crear o elegir usuario"])
        cu2(["Registrar uso tecnológico del día"])
        cu3(["Ver semáforo, semana y racha"])
        cu4(["Responder cuestionario de percepción"])
        cu5(["Recibir recomendaciones personalizadas"])
        cu6(["Cargar datos de demostración"])
        cu7(["Analizar el grupo: patrones,<br/>diferencias y similitudes"])
        cu8(["Exportar reportes (TXT y CSV)"])
        val(["Validar datos ingresados"])
    end

    persona --- cu1
    persona --- cu2
    persona --- cu3
    persona --- cu4
    persona --- cu5
    persona --- cu8
    analista --- cu6
    analista --- cu7
    analista --- cu8

    cu1 -.->|incluye| val
    cu2 -.->|incluye| val
    cu4 -.->|incluye| val

    classDef actor fill:#fff4d6,stroke:#b7791f,color:#333,stroke-width:2px
```

Imagen: [`01_casos_de_uso.png`](01_casos_de_uso.png)

## 2. Diagrama de flujo: menú principal

*Unidad 2 · Diagrama de flujo*

Ciclo principal del programa: se muestra el menú, se lee la opción y se ejecuta la acción hasta que la persona elige salir. Los errores se informan sin cerrar el programa.

```mermaid
flowchart TD
    inicio(["Inicio"]) --> menu["Mostrar bienvenida, menú<br/>y usuario activo"]
    menu --> leer[/"Leer la opción escrita"/]
    leer --> salir{"¿Opción = 0?"}
    salir -- Sí --> fin(["Despedida y fin"])
    salir -- No --> valida{"¿Opción válida?"}
    valida -- No --> aviso1["Mostrar 'Opción no válida'"]
    aviso1 --> menu
    valida -- Sí --> accion["Ejecutar la acción elegida (1 a 9)"]
    accion --> error{"¿Hubo error de<br/>validación o de archivo?"}
    error -- Sí --> aviso2["Mostrar un aviso claro<br/>sin cerrar el programa"]
    error -- No --> menu
    aviso2 --> menu
    leer -. "fin de entrada o Ctrl+C" .-> fin
```

Imagen: [`02_flujo_menu_principal.png`](02_flujo_menu_principal.png)

## 3. Diagrama de flujo: registrar el uso del día

*Unidad 2 y 3 · Condicionales y ciclos*

Muestra las decisiones (fecha válida, registro existente, minutos en cero) y el **ciclo** que recorre las seis categorías de uso.

```mermaid
flowchart TD
    A(["Inicio: opción 2"]) --> B["Elegir o crear usuario<br/>(si no hay uno activo)"]
    B --> C[/"Pedir la fecha (Enter = hoy)"/]
    C --> D{"¿Fecha válida?"}
    D -- No --> Z(["Volver al menú<br/>(con un aviso)"])
    D -- Sí --> E{"¿Ya hay<br/>registro?"}
    E -- "Sí, y no reemplazar" --> Z
    E -- "No, o sí reemplazar" --> F
    F[/"CICLO por cada categoría:<br/>pedir minutos y minutos nocturnos"/] --> G["Validar (entero de 0 a 1440) y agregar<br/>a la lista si hay minutos"]
    G --> H{"¿Faltan?"}
    H -- Sí --> F
    H -- No --> I{"¿Hay datos?"}
    I -- No --> Z
    I -- Sí --> J["Guardar en JSON, calcular índice y semáforo<br/>y mostrar recomendaciones"]
    J --> Z
```

Imagen: [`03_flujo_registrar_uso.png`](03_flujo_registrar_uso.png)

## 4. Diagrama de flujo: índice de bienestar y semáforo

*Unidad 3 · Estructuras lógicas y repetitivas*

Explica cómo se calcula el índice de 0 a 100 (penalizaciones por exceso y por uso nocturno, bono por uso productivo) y cómo se clasifica en verde, amarillo o rojo.

```mermaid
flowchart TD
    A(["Inicio: registros de un día"]) --> B["Sumar los minutos por categoría (reduce)<br/>índice = 100"]
    B --> C["CICLO: tomar la siguiente categoría<br/>y compararla con su límite diario"]
    C --> D{"¿Excede?"}
    D -- Sí --> E["Restar min(25, exceso relativo × 25)"]
    D -- No --> F
    E --> F{"¿Faltan?"}
    F -- Sí --> C
    F -- No --> G{"¿Noche > 30?"}
    G -- Sí --> H["Restar min(25, exceso relativo × 25)<br/>por los minutos usados después de las 23:00"]
    G -- No --> I
    H --> I["Sumar bono productivo (hasta +10)<br/>y acotar el índice entre 0 y 100"]
    I --> J{"¿≥ 75?"}
    J -- Sí --> V(["VERDE"])
    J -- No --> K{"¿≥ 50?"}
    K -- Sí --> W(["AMARILLO"])
    K -- No --> X(["ROJO"])

    style V fill:#c6f6d5,stroke:#2f855a
    style W fill:#fefcbf,stroke:#b7791f
    style X fill:#fed7d7,stroke:#c53030
```

Imagen: [`04_flujo_indice_semaforo.png`](04_flujo_indice_semaforo.png)

## 5. Diagrama de flujo: análisis grupal

*Unidad 4 · Programación funcional*

Es una **tubería de transformaciones**: filtrar, agrupar, promediar y combinar resultados para encontrar patrones, diferencias y similitudes entre perfiles.

```mermaid
flowchart LR
    A[("Usuarios, registros y<br/>cuestionarios")] --> B["Elegir datos:<br/>reales, demostración o todos<br/>(filter)"]
    B --> C["Agrupar por perfil<br/>(groupby)"]
    B --> F["Último cuestionario<br/>de cada persona"]
    C --> D["Promedio diario por categoría<br/>y uso nocturno (reduce)"]
    C --> E["Índice y semáforo por<br/>día-persona (map)"]
    F --> G["Puntajes: beneficio,<br/>control y global"]
    D --> H["Comparar perfiles:<br/>similitudes y diferencias"]
    D --> I["Medidas por persona:<br/>nocturno, ocio, índice"]
    G --> I
    I --> J["Correlaciones de Pearson"]
    G --> K["Cuadrante de percepción"]
    H --> L["Redactar hallazgos<br/>y advertencias"]
    E --> L
    J --> L
    K --> L
    L --> M["Reporte grupal<br/>(consola o archivo)"]
```

Imagen: [`05_flujo_analisis_grupal.png`](05_flujo_analisis_grupal.png)

## 6. Arquitectura del sistema

*Unidad 1 · Arquitectura de software*

Arquitectura **por capas**: cada capa solo depende de las que están debajo. El núcleo funcional (`analisis.py`) no lee ni escribe archivos, por eso es fácil de probar.

```mermaid
flowchart TB
    persona(["Persona usuaria<br/>(consola)"])

    P["<b>1. Capa de presentación</b><br/>main.py · interfaz_cli.py · reportes.py · recorrido.py<br/>Menú, entradas validadas, tablas y barras de texto"]
    L["<b>2. Capa de lógica de negocio</b><br/>servicios.py · grupal.py<br/>Validaciones, semáforo, recomendaciones,<br/>patrones, diferencias y similitudes del grupo"]
    F["<b>3. Núcleo funcional (funciones puras)</b><br/>analisis.py<br/>map · filter · reduce · compose · recursión,<br/>índice de bienestar y estadística"]
    D["<b>4. Dominio y configuración</b><br/>modelos.py · reglas.py<br/>Clases inmutables, límites y umbrales"]
    A["<b>5. Capa de datos</b><br/>repositorio.py · datos_demo.py<br/>Lectura y escritura JSON, datos simulados"]
    J[("datos/bienestar.json")]

    persona <-->|"escribe y lee"| P
    P -->|"pide resultados"| L
    L -->|"calcula con"| F
    F -->|"usa"| D
    P -->|"guarda y consulta"| A
    A -->|"construye"| D
    A <-->|"archivo"| J

    classDef capa fill:#eef6ff,stroke:#2b6cb0,color:#1a202c,text-align:left
    class P,L,F,D,A capa
```

Imagen: [`06_arquitectura.png`](06_arquitectura.png)

## 7. Diagrama de clases

*Diseño de datos*

Las clases de datos son inmutables (`frozen=True`). `RepositorioJSON` guarda y recupera todo; `AplicacionCLI` coordina la interacción.

```mermaid
classDiagram
    direction LR
    class Usuario {
        +str id
        +str nombre
        +str perfil
        +int edad
        +str origen
    }
    class RegistroUso {
        +str usuario_id
        +str fecha
        +str categoria
        +int minutos
        +int nocturno_min
    }
    class RespuestaCuestionario {
        +str usuario_id
        +str fecha
        +tuple respuestas
    }
    class Pregunta {
        +str texto
        +str dimension
        +bool invertida
    }
    class ResumenDia {
        +str fecha
        +int total_min
        +int nocturno_min
        +float indice
        +str semaforo
    }
    class RepositorioJSON {
        +cargar()
        +guardar()
        +agregar_usuario()
        +reemplazar_dia()
        +agregar_cuestionario()
        +registros_de()
        +importar()
    }
    class AplicacionCLI {
        +Usuario usuario
        +ejecutar()
        +accion_registrar_uso()
        +accion_semaforo()
        +accion_cuestionario()
        +accion_analisis_grupal()
        +accion_exportar()
    }
    class AnalisisGrupal {
        +int n_usuarios
        +dict promedios_por_perfil
        +tuple similitudes
        +tuple diferencias
        +tuple correlaciones
        +tuple hallazgos
    }

    Usuario "1" --> "*" RegistroUso : registra
    Usuario "1" --> "*" RespuestaCuestionario : responde
    RespuestaCuestionario ..> Pregunta : se puntúa con
    RegistroUso ..> ResumenDia : se resume en
    RepositorioJSON o-- Usuario
    RepositorioJSON o-- RegistroUso
    RepositorioJSON o-- RespuestaCuestionario
    AplicacionCLI --> RepositorioJSON : usa
    AplicacionCLI ..> ResumenDia : muestra
    AplicacionCLI ..> AnalisisGrupal : muestra
```

Imagen: [`07_clases.png`](07_clases.png)

## 8. Diagrama de secuencia: registrar el uso del día

*Diseño de interacción*

Muestra el orden de las llamadas entre módulos cuando una persona registra su uso y recibe el semáforo.

```mermaid
sequenceDiagram
    actor P as Persona
    participant C as interfaz_cli
    participant S as servicios
    participant R as repositorio
    participant A as analisis
    participant T as reportes

    P->>C: Elige la opción 2 (registrar uso)
    C->>S: validar_fecha(texto, hoy)
    S-->>C: fecha en formato ISO
    loop Por cada categoría
        C->>P: Pide minutos y minutos nocturnos
        P-->>C: Respuestas
        C->>S: crear_registro(...)
        S-->>C: RegistroUso validado
    end
    C->>R: reemplazar_dia(usuario, fecha, registros)
    R-->>C: Día guardado en el archivo JSON
    C->>S: resumir_dia(registros, fecha)
    S->>A: calcular_indice(registros)
    A-->>S: índice de 0 a 100
    S-->>C: ResumenDia con semáforo
    C->>S: generar_recomendaciones(resumen)
    S-->>C: Lista de consejos
    C->>T: reporte_dia(usuario, resumen, consejos)
    T-->>C: Líneas de texto
    C-->>P: Muestra semáforo y recomendaciones
```

Imagen: [`08_secuencia_registrar_uso.png`](08_secuencia_registrar_uso.png)

---

### Cómo volver a generar las imágenes

Si cambias un archivo de `fuente/`, regenera su PNG con Mermaid CLI (requiere Node.js):

```bash
npx @mermaid-js/mermaid-cli -i docs/diagramas/fuente/06_arquitectura.mmd -o docs/diagramas/06_arquitectura.png -s 2 -b white
```
