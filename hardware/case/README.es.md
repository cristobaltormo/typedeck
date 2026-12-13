# Caja impresa en 3D

Una caja de dos piezas para la Arduino Leonardo con el USB Host Shield encima. Se imprime sin soportes y se cierra con cuatro
tornillos. [English](README.md)

<p align="center">
  <img src="../../docs/images/case.png" alt="La caja abierta, con las dos placas dibujadas como bloques simples, y cerrada" width="100%">
</p>

## Ficheros

| Fichero | Para qué |
|---|---|
| [`case.3mf`](case.3mf) | imprimir: las dos piezas en una placa, en milímetros y ya orientadas |
| [`base.stl`](base.stl), [`lid.stl`](lid.stl) | imprimir, un fichero por pieza (base y tapa); lo que piden casi todos los servicios de impresión |
| [`base.step`](base.step), [`lid.step`](lid.step) | editar en Fusion, FreeCAD, SolidWorks, Onshape y similares |
| [`case.py`](case.py) | el original: cada medida es un valor con nombre al principio |

## Qué necesitas

| Pieza | Cantidad | Notas |
|---|---|---|
| Base impresa | 1 | 82 × 65,3 × 28,7 mm, unos 34 g |
| Tapa impresa | 1 | 82 × 65,3 × 17,2 mm, unos 17 g |
| Tornillos M3 × 10 mm autorroscantes para plástico, cabeza alomada | 4 | hacen su propia rosca en los agujeros de 2,6 mm de la base; también valen de 8 a 12 mm, los de 16 mm son demasiado largos |

Sin tuercas, sin insertos y sin tornillos para las placas: la Leonardo se apoya en cuatro pivotes.

## Si encaja con tus placas

Está hecha para una Keystudio Leonardo R3 (KS0248) y un USB Host Shield 2.0 de Yanmis. La Leonardo sigue el plano oficial de
Arduino, así que otras Leonardo de tamaño normal con micro-USB deberían encajar. Los shields cambian más de un fabricante a otro.
Comprueba el tuyo:

- el shield es el corto, de unos 55 mm, con el conector USB en el mismo lado que el micro-USB de la Leonardo;
- la clavija USB del teclado, con su funda, cabe por una abertura de 17 × 11 mm, y la micro-USB por una de 11 × 8 mm. Los conectores
  quedan por detrás de la pared, así que los adaptadores anchos no llegan;
- nada del shield sobresale más de 11 mm sobre su placa, salvo el botón de reset, que tiene una ventana encima.

**Qué está probado:** el shield no se midió con calibre; sus medidas salen de fotos, contrastadas con la primera impresión. La
base es la que se usa a diario en el equipo de referencia. La tapa cambió después de esa impresión: tenía un tubo guía estrecho
sobre el botón de reset del shield que no coincidía y chocaba con él. Ahora es una ventana abierta con 3 mm de margen por cada
lado. Esta versión de la tapa ha pasado las comprobaciones del modelo, pero todavía no se ha impreso.

## Ajustes de impresión

| Ajuste | Valor |
|---|---|
| Material | PETG |
| Boquilla y capa | 0,4 mm, 0,2 mm |
| Paredes | 5 en la base, 4 en la tapa |
| Relleno | 20 %, 5 capas arriba y 5 abajo |
| Soportes, borde | ninguno |
| Orientación | tal como viene: la base con la parte abierta hacia arriba, la tapa con la cara exterior sobre la cama |

El borde superior de la abertura USB del teclado es un puente de 17 mm: imprime los puentes despacio (20 a 30 mm/s) y con el
ventilador al máximo. El borde de 10 mm sobre la abertura del conector de alimentación solo se sujeta por un extremo, así que puede
caer un poco. No afecta al encaje; si a tu impresora le cuesta, pinta un soporte pequeño bajo ese borde.

## Montaje

1. Desenchufa todo y apila el shield sobre la Leonardo.
2. Baja las placas a la base, con los conectores USB hacia las aberturas, hasta que la Leonardo descanse en los cuatro pivotes. No la
   fuerces: si un pivote entra justo, líjalo un poco.
3. Pon la tapa con la ventana sobre el botón de reset del shield y el agujero redondo pequeño sobre el de la Leonardo.
4. Aprieta los cuatro tornillos hasta que la tapa cierre, y no más: la rosca es de plástico. Si la vuelves a abrir, gira el tornillo
   hacia atrás hasta que caiga en su rosca antes de apretar.

Los dos botones reinician la placa. Pulsa el de la ventana con la punta de un bolígrafo, o el de la Leonardo por el agujero
redondo con un clip estirado.

## Sin impresora

Puedes encargarla en [Capalia 3D](https://capalia3d.com/en?ref=CRISTOBAL-835): sube `base.stl` y `lid.stl`, elige PETG y ves el
precio antes de pagar. Envía a la península y se paga con Bizum. Los cuatro tornillos no van en los ficheros, así que cómpralos
aparte o pregunta a la tienda.

Es la tienda de un amigo y el enlace es de afiliado, así que puede que reciba algo si compras desde él. Los ficheros son los mismos
para todo el mundo y sirven en cualquier otro servicio de impresión.

## Cambiarla

Edita los valores del principio de `case.py` y ejecútalo con Python 3.11 a 3.14 y [build123d](https://github.com/gumyr/build123d)
0.13. Se detiene si una pieza toca una placa o la otra pieza, o tapa el botón de reset, y si no, vuelve a escribir los ficheros
STEP, STL y 3MF:

```sh
python3 -m venv .venv-case
.venv-case/bin/pip install build123d==0.13.0
.venv-case/bin/python hardware/case/case.py
```

`RESET2` es la posición del botón de reset del shield y la ventana lo sigue, `USBA_Y` el centro de su conector USB y `TOP_CLEAR` el aire sobre las placas. Las
posiciones se miden desde la esquina de la Leonardo junto al conector de alimentación. Si la imprimes con otro shield, cuéntanos en una
incidencia si encaja.

## Licencia

MIT, como el resto del proyecto.
