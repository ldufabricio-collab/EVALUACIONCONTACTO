# 3. Guion del video demostrativo

**Duración sugerida:** 5 a 7 minutos · **Grabación:** pantalla completa de la consola (por ejemplo con OBS Studio, la Barra de juegos de Windows con `Win + G`, o Zoom/Meet compartiendo pantalla). Habla con calma y deja 2 segundos de pausa en cada resultado.

## Preparación (antes de grabar)

1. Abre una terminal en la carpeta del proyecto y haz la letra de la consola más grande (`Ctrl` + rueda del ratón).
2. Borra datos de pruebas anteriores: elimina `datos/bienestar.json` si existe.
3. Comprueba que funciona: `python main.py --recorrido`.

## Guion

| Min | Qué se ve en pantalla | Qué decir |
|---|---|---|
| 0:00 | Portada de la presentación | «Soy Pablo Benavides, de la asignatura Lógica de Programación. Presentamos *Bienestar Digital*, un sistema que ayuda a equilibrar el uso de la tecnología.» |
| 0:30 | Diapositiva del problema | «Las personas no saben cuánto ni cuándo usan la tecnología. El primer paso para equilibrarla es medirla.» |
| 1:00 | Diagrama de arquitectura | «El sistema tiene cinco capas. El núcleo funcional no toca archivos, por eso es fácil de probar.» |
| 1:30 | Terminal: `python main.py` | «Este es el menú principal.» Opción **9**: leer en voz alta una idea del impacto de la tecnología. |
| 2:00 | Opción **1** | Crear usuario: nombre, perfil Estudiante, edad. «Las entradas se validan: si escribo letras, el programa vuelve a preguntar.» (Escribe una letra a propósito en la edad). |
| 2:45 | Opción **2** | Registrar el día: estudio 150, aprendizaje 30, redes 140 (50 nocturnos), entretenimiento 180 (60 nocturnos), mensajería 60. Mostrar el **semáforo amarillo** y las recomendaciones. |
| 3:45 | Opción **4** | Cuestionario con respuestas 4, 4, 5, 4, 2, 4. «Valora la tecnología pero siente poco control.» |
| 4:15 | Opción **8** y luego **6** | Cargar datos de demostración y elegir «solo demostración». Señalar: **similitudes**, **diferencias** y **hallazgos**. Decir claramente: «Estos datos son simulados». |
| 5:30 | Opción **7** | Exportar el reporte grupal; mostrar el archivo creado en `reportes/`. |
| 6:00 | Editor con `analisis.py` | Mostrar `calcular_indice` y `compose`: «Aquí aplicamos programación funcional». |
| 6:30 | Terminal: `python -m unittest discover` | «78 pruebas automáticas pasan.» |
| 6:45 | Diapositiva de conclusiones | «Limitaciones: datos autoinformados, límites de referencia y análisis orientativo. Gracias.» |

## Alternativa rápida

Si quieres una demostración sin errores de tecleo, ejecuta:

```bash
python main.py --recorrido --pausa 1
```

El programa "escribe" las respuestas por ti con un segundo de pausa entre cada una. Puedes narrar encima mientras se ejecuta.

## Lista de comprobación del video

- [ ] Se escucha claramente la voz.
- [ ] Se ve el funcionamiento del software (registro, semáforo, análisis grupal).
- [ ] Se aclara que los datos de demostración son simulados.
- [ ] Se menciona al menos una limitación.
- [ ] Dura menos de 8 minutos.
- [ ] El enlace al video está en el README (o se entrega en el aula virtual).
