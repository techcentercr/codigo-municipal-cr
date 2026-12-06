// Informe de mejoras del sitio — Código Municipal de Costa Rica
// Genera download/informe-mejoras-sitio.docx (R1 + DM-1, 3 secciones, TOC)
'use strict';
const {
  Document, Packer, Paragraph, TextRun, Table, TableRow, TableCell, ImageRun,
  PageBreak, Header, Footer, PageNumber, NumberFormat, AlignmentType, HeadingLevel,
  WidthType, BorderStyle, ShadingType, TableLayoutType, SectionType, TableOfContents,
} = require("docx");
const fs = require("fs");

/* ---------- paleta DM-1 (Deep Cyan — informe técnico) ---------- */
const P = {
  bg: "162235", accent: "37DCF2",
  cover: { titleColor: "FFFFFF", subtitleColor: "B0B8C0", metaColor: "90989F", footerColor: "687078" },
  table: { headerBg: "1B6B7A", headerText: "FFFFFF", accentLine: "1B6B7A", innerLine: "C8DDE2", surface: "EDF3F5" },
  primary: "0A1628", body: "000000", secondary: "5B6E85",
};

const NB = { style: BorderStyle.NONE, size: 0, color: "FFFFFF" };
const noBorders = { top: NB, bottom: NB, left: NB, right: NB };
const allNoBorders = { top: NB, bottom: NB, left: NB, right: NB, insideHorizontal: NB, insideVertical: NB };

/* ---------- cálculo de título (texto latino) ---------- */
function estimateTextWidth(text, pt) {
  let w = 0;
  for (const ch of text) {
    const code = ch.codePointAt(0);
    const isCJK = (code >= 0x4E00 && code <= 0x9FFF) || (code >= 0x3000 && code <= 0x303F);
    w += isCJK ? pt * 20 : pt * 11;
  }
  return w;
}
function splitTitleLines(title, charsPerLine) {
  if (title.length <= charsPerLine) return [title];
  const breakAfter = new Set([..." \t", ..."-_—–·/", ...",.;:"]);
  const lines = [];
  let rest = title;
  while (rest.length > charsPerLine) {
    let at = -1;
    for (let i = charsPerLine; i >= Math.floor(charsPerLine * 0.6); i--) {
      if (i < rest.length && breakAfter.has(rest[i - 1])) { at = i; break; }
    }
    if (at === -1) at = charsPerLine;
    lines.push(rest.slice(0, at).trim());
    rest = rest.slice(at).trim();
  }
  if (rest) lines.push(rest);
  if (lines.length > 1 && lines[lines.length - 1].length <= 2) {
    const last = lines.pop();
    lines[lines.length - 1] += " " + last;
  }
  return lines;
}
function calcTitleLayout(title, maxWidthTwips, preferredPt = 40, minPt = 24) {
  let titlePt = preferredPt, lines;
  const cplFor = (pt) => Math.max(2, Math.floor(maxWidthTwips / (estimateTextWidth(title, pt) / title.length)));
  while (titlePt >= minPt) {
    const cpl = cplFor(titlePt);
    lines = splitTitleLines(title, cpl);
    if (lines.length <= 3 && lines.every(l => estimateTextWidth(l, titlePt) <= maxWidthTwips)) break;
    titlePt -= 2;
  }
  return { titlePt, titleLines: lines };
}
function calcCoverSpacing(params) {
  const { titleLineCount = 1, titlePt = 36, hasSubtitle = false, hasEnglishLabel = false,
    metaLineCount = 0, fixedHeight = 800, pageHeight = 16838 } = params;
  const SAFETY = 1200;
  const usable = pageHeight - SAFETY;
  const contentH = titleLineCount * (titlePt * 23 + 200) + (hasSubtitle ? (12 * 23 + 600) : 0) +
    (hasEnglishLabel ? (9 * 23 + 600) : 0) + metaLineCount * (10 * 23 + 100) + fixedHeight + 3 * 300;
  const rem = Math.max(usable - contentH, 400);
  const FOOTER_MIN = 800;
  const rawTop = Math.floor(rem * 0.45), rawBottom = Math.floor(rem * 0.45);
  const bottomSpacing = Math.max(rawBottom, FOOTER_MIN);
  const topSpacing = Math.max(rawTop - Math.max(0, FOOTER_MIN - rawBottom), 400);
  return { topSpacing, midSpacing: Math.max(rem - topSpacing - bottomSpacing, 0), bottomSpacing };
}

/* ---------- portada R1 ---------- */
function buildCoverR1(config) {
  const C = config.palette, padL = 1200, padR = 800;
  const availableWidth = 11906 - padL - padR - 300;
  const { titlePt, titleLines } = calcTitleLayout(config.title, availableWidth, 40, 24);
  const titleSize = titlePt * 2;
  const spacing = calcCoverSpacing({
    titleLineCount: titleLines.length, titlePt,
    hasSubtitle: !!config.subtitle, hasEnglishLabel: !!config.englishLabel,
    metaLineCount: (config.metaLines || []).length, fixedHeight: 400,
  });
  const accentLeft = { style: BorderStyle.SINGLE, size: 8, color: C.accent, space: 12 };
  const children = [];
  children.push(new Paragraph({ spacing: { before: spacing.topSpacing } }));
  if (config.englishLabel) {
    children.push(new Paragraph({
      indent: { left: padL, right: padR }, spacing: { after: 500 },
      border: { bottom: { style: BorderStyle.SINGLE, size: 6, color: C.accent, space: 8 } },
      children: [new TextRun({ text: config.englishLabel.split("").join("  "), size: 18, color: C.accent,
        font: { ascii: "Arial" }, characterSpacing: 40 })],
    }));
  }
  for (let i = 0; i < titleLines.length; i++) {
    children.push(new Paragraph({
      indent: { left: padL },
      spacing: { after: i < titleLines.length - 1 ? 100 : 300, line: Math.ceil(titlePt * 23), lineRule: "atLeast" },
      children: [new TextRun({ text: titleLines[i], size: titleSize, bold: true,
        color: C.cover.titleColor, font: { ascii: "Arial" } })],
    }));
  }
  if (config.subtitle) {
    children.push(new Paragraph({
      indent: { left: padL, right: padR }, spacing: { after: 800, line: 312 },
      children: [new TextRun({ text: config.subtitle, size: 24, color: C.cover.subtitleColor,
        font: { ascii: "Arial" } })],
    }));
  }
  for (const line of (config.metaLines || [])) {
    children.push(new Paragraph({
      indent: { left: padL + 200, right: padR }, spacing: { after: 80 },
      border: { left: accentLeft },
      children: [new TextRun({ text: line, size: 22, color: C.cover.metaColor, font: { ascii: "Arial" } })],
    }));
  }
  children.push(new Paragraph({ spacing: { before: spacing.bottomSpacing } }));
  children.push(new Paragraph({
    indent: { left: padL, right: padR },
    border: { top: { style: BorderStyle.SINGLE, size: 2, color: C.accent, space: 8 } },
    spacing: { before: 200 },
    children: [
      new TextRun({ text: config.footerLeft || "", size: 16, color: C.cover.footerColor, font: { ascii: "Arial" } }),
      new TextRun({ text: "                                        " }),
      new TextRun({ text: config.footerRight || "", size: 16, color: C.cover.footerColor, font: { ascii: "Arial" } }),
    ],
  }));
  return [new Table({
    width: { size: 100, type: WidthType.PERCENTAGE },
    layout: TableLayoutType.FIXED,
    borders: allNoBorders,
    rows: [new TableRow({
      height: { value: 16838, rule: "exact" },
      children: [new TableCell({
        shading: { type: ShadingType.CLEAR, fill: C.bg }, borders: noBorders, verticalAlign: "top",
        children,
      })],
    })],
  })];
}

/* ---------- helpers de cuerpo ---------- */
function h1(text) {
  return new Paragraph({
    heading: HeadingLevel.HEADING_1,
    spacing: { before: 360, after: 160, line: 312 },
    children: [new TextRun({ text, bold: true, size: 32, color: P.primary, font: { ascii: "Times New Roman" } })],
  });
}
function h2(text) {
  return new Paragraph({
    heading: HeadingLevel.HEADING_2,
    spacing: { before: 240, after: 120, line: 312 },
    children: [new TextRun({ text, bold: true, size: 28, color: P.primary, font: { ascii: "Times New Roman" } })],
  });
}
function body(runsOrText) {
  const runs = typeof runsOrText === "string"
    ? [new TextRun({ text: runsOrText, size: 24, color: P.body, font: { ascii: "Times New Roman" } })]
    : runsOrText;
  return new Paragraph({
    alignment: AlignmentType.JUSTIFIED,
    spacing: { after: 140, line: 312 },
    children: runs,
  });
}
function t(text, opts) { return new TextRun(Object.assign({ text, size: 24, color: P.body, font: { ascii: "Times New Roman" } }, opts || {})); }
function bullet(text, bold0) {
  const runs = [];
  if (bold0) runs.push(new TextRun({ text: bold0, bold: true, size: 24, color: P.body, font: { ascii: "Times New Roman" } }));
  runs.push(new TextRun({ text, size: 24, color: P.body, font: { ascii: "Times New Roman" } }));
  return new Paragraph({ bullet: { level: 0 }, spacing: { after: 100, line: 312 }, children: runs });
}
function caption(text) {
  return new Paragraph({
    keepNext: true, spacing: { before: 160, after: 80, line: 312 },
    children: [new TextRun({ text, bold: true, size: 21, color: P.primary, font: { ascii: "Times New Roman" } })],
  });
}
function figCaption(text) {
  return new Paragraph({
    alignment: AlignmentType.CENTER, spacing: { before: 80, after: 160, line: 312 },
    children: [new TextRun({ text, size: 21, color: P.secondary, font: { ascii: "Times New Roman" } })],
  });
}
function cell(text, opts) {
  opts = opts || {};
  return new TableCell({
    width: { size: opts.w || 25, type: WidthType.PERCENTAGE },
    shading: opts.header ? { type: ShadingType.CLEAR, fill: P.table.headerBg }
      : (opts.zebra ? { type: ShadingType.CLEAR, fill: P.table.surface } : undefined),
    margins: { top: 70, bottom: 70, left: 120, right: 120 },
    children: [new Paragraph({
      alignment: opts.center ? AlignmentType.CENTER : AlignmentType.LEFT,
      spacing: { line: 312 },
      children: [new TextRun({ text, bold: !!opts.header || !!opts.bold, size: 20,
        color: opts.header ? P.table.headerText : P.body, font: { ascii: "Times New Roman" } })],
    })],
  });
}
function tabla(headers, widths, rows) {
  return new Table({
    width: { size: 100, type: WidthType.PERCENTAGE },
    layout: TableLayoutType.FIXED,
    borders: {
      top: { style: BorderStyle.SINGLE, size: 2, color: P.table.accentLine },
      bottom: { style: BorderStyle.SINGLE, size: 2, color: P.table.accentLine },
      left: NB, right: NB,
      insideHorizontal: { style: BorderStyle.SINGLE, size: 1, color: P.table.innerLine },
      insideVertical: NB,
    },
    rows: [
      new TableRow({
        tableHeader: true, cantSplit: true,
        children: headers.map((h, i) => cell(h, { header: true, w: widths[i] })),
      }),
      ...rows.map((r, ri) => new TableRow({
        cantSplit: true,
        children: r.map((c, i) => cell(c, { w: widths[i], zebra: ri % 2 === 1, bold: i === 0 && r.length > 2 })),
      })),
    ],
  });
}

/* ---------- figura (captura móvil) ---------- */
function pngSize(buf) {
  return { w: buf.readUInt32BE(16), h: buf.readUInt32BE(20) };
}
const shotPath = "/home/z/my-project/android-build/prueba-movil.png";
let figura1 = null;
if (fs.existsSync(shotPath)) {
  const buf = fs.readFileSync(shotPath);
  const d = pngSize(buf);
  const displayW = 260;
  const displayH = Math.round(displayW * (d.h / d.w));
  figura1 = new Paragraph({
    alignment: AlignmentType.CENTER, spacing: { before: 120 },
    children: [new ImageRun({ data: buf, transformation: { width: displayW, height: displayH }, type: "png" })],
  });
}

/* ---------- contenido ---------- */
const FONT = { ascii: "Times New Roman" };

const cuerpo = [];

/* 1. Resumen ejecutivo */
cuerpo.push(h1("1. Resumen ejecutivo"));
cuerpo.push(body([
  t("Este informe evalúa el sitio web autónomo del "), t("Código Municipal de Costa Rica (Ley N.º 7794)", { bold: true }),
  t(" —una página única de 418 KB con búsqueda asistida por IA, mapa de conexiones entre artículos y app Android asociada— y propone un plan de mejoras priorizado. La evaluación combinó la revisión completa del código fuente (887 líneas de plantilla), pruebas funcionales en navegador con consola de errores, una prueba de vista móvil de 375 px y la verificación del conjunto de datos contra la estructura del texto oficial consolidado."),
]));
cuerpo.push(body([
  t("El balance es positivo: la aplicación funciona sin errores de consola, la búsqueda local expande sinónimos correctamente, el tema claro/oscuro persiste sin destello, el mapa de conexiones dibuja sus estadísticas (67 citas explícitas, 74 artículos con vínculos directos y 2 040 pares por afinidad temática) y la numeración de los 204 artículos es continua del 1 al 197 más siete variantes bis/ter, en coincidencia con la versión consolidada oficial. La vista móvil no presenta desbordes horizontales."),
]));
cuerpo.push(body([
  t("Se identificaron "), t("doce mejoras", { bold: true }),
  t(", organizadas en tres niveles de prioridad. Tres son de prioridad alta: el resaltado de coincidencias no marca palabras con tildes (defecto confirmado en pruebas: 12 resultados mostrados y 0 marcas), la aplicación carece de direcciones en la URL para compartir o enlazar artículos, y las consultas a la IA no tienen tiempo límite de espera. El plan completo se estima en "),
  t("15 a 23 horas de trabajo distribuidas en cuatro fases", { bold: true }),
  t(", con la primera fase ejecutable en una sola jornada."),
]));

/* 2. Alcance y método */
cuerpo.push(h1("2. Alcance y método de la evaluación"));
cuerpo.push(body([
  t("La auditoría cubre cinco dimensiones: funcionamiento e interfaz (pestañas de búsqueda, conexiones, artículos y transitorios), motor de búsqueda local y flujo de consultas con IA, accesibilidad y experiencia móvil, calidad y trazabilidad de los datos, y preparación para publicación y distribución (despliegue web y APK). Quedan fuera del alcance el rediseño visual y cualquier cambio de contenido normativo, que son decisiones editoriales aparte."),
]));
cuerpo.push(body([
  t("El método tuvo cuatro pasos. Primero se leyó el código fuente completo de la plantilla generadora (plantilla.html, 887 líneas) y el script que inyecta los datos. Segundo, se ejecutó la página en un navegador sin interfaz gráfica y se ejercitaron las funciones principales: búsqueda con y sin sinónimos, apertura de fichas de artículo, pestaña de conexiones, cambio de tema y prueba de resaltado con tildes. Tercero, se comprobó la vista de 375 px de ancho midiendo el desbordamiento horizontal real del documento. Cuarto, se analizaron los datos embebidos con un script Python para verificar continuidad de numeración, estados de artículos y campos faltantes."),
]));
cuerpo.push(body([
  t("Todas las cifras que aparecen en este informe provienen de esas mediciones; ninguna es estimación de memoria. Los tiempos de implementación sí son estimaciones de esfuerzo, y así se señalan en la tabla del plan de trabajo."),
]));

/* 3. Fortalezas */
cuerpo.push(h1("3. Estado actual: fortalezas verificadas"));
cuerpo.push(body([
  t("Antes de proponer cambios conviene fijar qué no conviene tocar, porque funciona y está bien resuelto. La arquitectura de archivo único —interfaz, estilos, lógica y datos en un solo documento HTML de 418 KB— hace que la página abra al instante, funcione sin conexión y se distribuya igual por archivo, por sitio web o dentro de la APK. El JavaScript está en modo estricto, escapa todo el texto dinámico antes de insertarlo y usa el elemento dialog nativo para las fichas, lo que elimina una familia completa de errores comunes."),
]));
cuerpo.push(body([
  t("En la prueba en navegador la página cargó sin un solo mensaje de consola ni error. La consulta «requisitos para ser alcalde» devolvió 12 tarjetas de resultados y activó la expansión de sinónimos («alcalde» se amplió con «ejecutivo» y «municipal»). La pestaña Conexiones dibujó el mapa del artículo inicial con 5 nodos y calculó sus cuatro estadísticas. El cambio de tema alternó a modo oscuro de inmediato y el título de la pestaña del navegador se mantuvo correcto en todo momento."),
]));
cuerpo.push(body([
  t("La vista móvil de 375 px de ancho no produce desbordamiento: el ancho de desplazamiento del documento coincide exactamente con el del viewport, y la barra de pestañas se desplaza de forma horizontal por diseño, que es el comportamiento esperado en teléfonos. La siguiente figura muestra la página tras la prueba."),
]));
if (figura1) { cuerpo.push(figura1); cuerpo.push(figCaption("Figura 1: vista móvil de 375 px durante la prueba de desbordes (tema oscuro activado).")); }
cuerpo.push(body([
  t("Los datos embebidos también resultaron sólidos. La tabla 1 resume el inventario verificado: no hay huecos de numeración entre el artículo 1 y el 197, los artículos con sufijo bis y ter están presentes, y los estados derogado y anulado están etiquetados individualmente. La estructura coincide con la versión consolidada de la Ley N.º 7794 publicada por SINALEVI, que cierra en el artículo 197 (vigencia) y cinco disposiciones transitorias."),
]));
cuerpo.push(caption("Tabla 1: inventario verificado del conjunto de datos embebido"));
cuerpo.push(tabla(
  ["Elemento", "Cantidad", "Detalle verificado"],
  [30, 18, 52],
  [
    ["Artículos", "204", "Numeración continua 1–197 más 7 variantes bis/ter; sin huecos"],
    ["Títulos", "10", "Con 35 capítulos en total"],
    ["Disposiciones transitorias", "5", "Con enlaces a los artículos que citan"],
    ["Artículos derogados", "2", "Art. 51 y Art. 132, con etiqueta DEROGADO"],
    ["Artículos anulados", "9", "Art. 182 a 190, con etiqueta ANULADO"],
    ["Citas explícitas entre artículos", "67", "Extraídas del texto oficial"],
    ["Pares por afinidad temática", "2 040", "Calculados automáticamente"],
    ["Artículos sin tema asignado", "7", "Pendiente de clasificación (mejora M11)"],
  ]
));
cuerpo.push(body([
  t("En accesibilidad básica la base también está bien puesta: hay estilo de foco visible, se respeta la preferencia de movimiento reducido, los controles tienen etiquetas aria y el idioma está declarado como es-CR. El botón de tema cambia el color de la barra del sistema en móviles mediante la etiqueta meta theme-color, un detalle que muchos sitios profesionales omiten."),
]));

/* 4. Mejoras */
cuerpo.push(h1("4. Mejoras propuestas y priorización"));
cuerpo.push(body([
  t("Las doce mejoras se describen en tres bloques según su prioridad. La tabla 2 ofrece la vista completa; las secciones 4.1 a 4.3 desarrollan cada una con su evidencia y su forma de implementación sugerida. El impacto indica el beneficio esperado para el usuario y el esfuerzo es una estimación de horas de desarrollo."),
]));
cuerpo.push(caption("Tabla 2: matriz de mejoras priorizadas"));
cuerpo.push(tabla(
  ["ID", "Mejora", "Impacto", "Esfuerzo", "Prioridad"],
  [8, 44, 20, 14, 14],
  [
    ["M1", "Resaltado de coincidencias insensible a tildes", "Alto", "1–2 h", "Alta"],
    ["M2", "Enlaces directos por URL (deep-links) y copiar enlace", "Alto", "3–4 h", "Alta"],
    ["M3", "Tiempo límite en las consultas a la IA", "Medio", "1 h", "Alta"],
    ["M4", "Campo «ir a artículo» y filtro en el árbol", "Medio-alto", "2–3 h", "Media"],
    ["M5", "Filtro «solo vigentes» en resultados y árbol", "Medio", "1–2 h", "Media"],
    ["M6", "PWA instalable para la versión publicada", "Medio", "2–3 h", "Media"],
    ["M7", "Metadatos de compartir (Open Graph y JSON-LD)", "Medio", "1 h", "Media"],
    ["M8", "Estilos de impresión para fichas", "Bajo-medio", "1–2 h", "Media"],
    ["M9", "Atributos ARIA y teclado en las pestañas", "Medio", "1–2 h", "Baja"],
    ["M10", "Botón compartir/copy en la ficha de artículo", "Bajo", "1 h", "Baja"],
    ["M11", "Clasificar los 7 artículos sin tema", "Bajo", "1–3 h", "Baja"],
    ["M12", "Minificar CSS/JS y preconnect del proveedor IA", "Bajo", "1 h", "Baja"],
  ]
));

cuerpo.push(h2("4.1 Prioridad alta"));
cuerpo.push(body([
  t("M1 — Resaltado insensible a tildes. ", { bold: true }),
  t("El buscador normaliza la consulta quitando acentos para comparar, pero el resaltador aplica esos términos normalizados sobre el texto original, que sí los tiene. Resultado confirmado en la prueba: la consulta «artículo vigente» produjo 12 tarjetas de resultados y ninguna marca de resaltado, porque «articulo» no coincide literalmente con «artículo». La corrección consiste en construir la expresión regular del resaltado convirtiendo cada vocal de los términos en su clase de acentos, por ejemplo «art[ií]culo», de modo que la marca aparezca también sobre el texto acentuado. Es el defecto más visible del sitio porque ocurre en cualquier búsqueda que incluya palabras con tilde."),
]));
cuerpo.push(body([
  t("M2 — Enlaces directos por URL. ", { bold: true }),
  t("La aplicación no guarda estado en la URL: no existe un enlace que abra un artículo concreto ni una búsqueda determinada, y al recargar se vuelve siempre a la pestaña inicial. Esto tiene tres consecuencias prácticas: no se puede compartir un artículo por WhatsApp o correo con un enlace que lo abra directamente, las fichas no se pueden citar en documentos, y en la APK el botón «atrás» del teléfono sale de la aplicación porque el historial del WebView está vacío. La solución es un enrutamiento ligero por fragmento —por ejemplo «#/articulo/art-14» y «#/buscar?q=...»— con un listener de hashchange que sincronice pestañas, fichas y búsquedas, y un botón «Copiar enlace» en cada ficha. La biblioteca no cambia; es lógica propia de unas cien líneas."),
]));
cuerpo.push(body([
  t("M3 — Tiempo límite de las consultas IA. ", { bold: true }),
  t("La llamada a /chat/completions solo se detiene con el botón manual. Si la conexión se queda colgada, el usuario ve el indicador de carga indefinidamente sin saber si algo falló. La corrección es combinar la señal de aborto manual con un temporizador de 90 segundos (AbortSignal.any con AbortSignal.timeout) y mostrar los segundos transcurridos junto al indicador, de modo que la espera siempre tenga final visible y mensaje accionable."),
]));

cuerpo.push(h2("4.2 Prioridad media"));
cuerpo.push(body([
  t("M4 — «Ir a artículo» y filtro en el árbol. ", { bold: true }),
  t("Hoy la única forma de llegar a un artículo sin buscar es recorrer el árbol de 10 títulos y 35 capítulos, y el selector de conexiones presenta las 204 opciones en una lista desplegable que en un teléfono es incómoda de recorrer. Un campo de texto rápido en la pestaña Artículos que acepte «85», «85-bis» o «transitorio 2» y salte o abra la ficha directamente resolvería ambos casos con la misma pieza, y puede reutilizarse como filtro del selector de conexiones."),
]));
cuerpo.push(body([
  t("M5 — Filtro «solo vigentes». ", { bold: true }),
  t("Once artículos de la base están derogados o anulados (2 derogados y 9 anulados) y se mezclan con los vigentes en resultados y árbol; solo los distingue una etiqueta pequeña. Un casillero persistente «ocultar derogados y anulados» en la pestaña de búsqueda y en el árbol permite leer el código vigente sin ruido sin perder la posibilidad de consultar los estados históricos cuando se desmarque."),
]));
cuerpo.push(body([
  t("M6 — PWA para la versión publicada. ", { bold: true }),
  t("El archivo local ya funciona sin conexión, pero el sitio publicado no instala ni almacena en caché. Añadir un manifest.json con nombre, colores e iconos y un service worker de caché primera respuesta hace que, tras una visita, el sitio abierto desde el navegador funcione sin conexión y se pueda instalar como aplicación en Android y escritorio. De paso conviene añadir un icono PNG de contacto de Apple, porque iOS no acepta el favicon SVG actual (mejora M7 lo complementa). Esta mejora se activa cuando el despliegue se concrete."),
]));
cuerpo.push(body([
  t("M7 — Metadatos de compartir. ", { bold: true }),
  t("La página no define og:title, og:description ni og:image, de modo que al compartir el enlace en WhatsApp o Telegram no aparece tarjeta con título e imagen, que es la presentación esperada para un recurso legal que se difunde. Añadir las cuatro etiquetas Open Graph y un bloque JSON-LD de tipo LegalDocument costará una hora y mejorará la difusión del sitio publicado."),
]));
cuerpo.push(body([
  t("M8 — Estilos de impresión. ", { bold: true }),
  t("No hay reglas @media print: imprimir una ficha de artículo saca la barra de pestañas, el encabezado y el pie, y corta el texto del artículo con los anchos de pantalla. Unas reglas de impresión que oculten la navegación y expandan la ficha activa permitirían archivar en papel o PDF un artículo con sus notas y conexiones, algo útil en el ámbito municipal."),
]));

cuerpo.push(h2("4.3 Prioridad baja"));
cuerpo.push(body([
  t("M9 — ARIA y teclado en las pestañas. ", { bold: true }),
  t("La barra de pestañas declara role tablist pero sus botones no tienen role tab, aria-selected ni controles asociados a los paneles, y no responde a las flechas del teclado. Completar esos atributos y el manejo de flechas deja la navegación conforme al patrón oficial de pestañas ARIA para usuarios de lector de pantalla."),
]));
cuerpo.push(body([
  t("M10 — Compartir en la ficha. ", { bold: true }),
  t("La ficha de artículo ofrece «preguntar a la IA» y «ver mapa», pero no copiar el texto ni compartir con navigator.share en móviles. Con M2 en su lugar, un tercer botón de compartir completa el circuito de difusión."),
]));
cuerpo.push(body([
  t("M11 — Completar los 7 temas faltantes. ", { bold: true }),
  t("Siete artículos carecen del campo tema que alimenta el buscador y el mapa. Revisarlos y clasificarlos (una hora de edición de datos como máximo) elimina las fichas «(sin tema)» que hoy se ven en el árbol."),
]));
cuerpo.push(body([
  t("M12 — Rendimiento menor. ", { bold: true }),
  t("El archivo pesa 418 KB y la mayor parte son datos, que no se pueden reducir sin perder contenido; minificar el CSS y el JavaScript del shell ahorraría unos 10 a 15 KB (3 a 4 %) y añadir preconnect al proveedor de IA configurado recorta milisegudios al primer uso de la IA. Es pulido fino, no una necesidad."),
]));

/* 5. Diagnóstico */
cuerpo.push(h1("5. Diagnóstico de las causas raíz"));
cuerpo.push(body([
  t("Los tres defectos de prioridad alta comparten un origen conceptual: la aplicación se construyó como documento local primero y como sitio web segundo. La normalización de tildes se aplicó solo al lado de comparación del buscador y no al del resaltado, porque en un documento sin compartir el resaltado era el único punto donde el texto original y el consultado se encuentran visualmente. La ausencia de estado en la URL responde al mismo patrón: en un archivo local el concepto de «enlace a un artículo» no existía, y cobró valor cuando llegó el sitio publicado y la APK."),
]));
cuerpo.push(body([
  t("El diseño de archivo único explica también lo que no está: un manifest y un service worker solo tienen sentido cuando hay un servidor que los sirva, y las metadatos Open Graph solo se ejercitan cuando alguien comparte una URL. No son descuidos del desarrollo original sino funcionalidades que pertenecen a la fase de publicación. El plan de la sección 6 las agrupa exactamente ahí."),
]));
cuerpo.push(body([
  t("En cuanto a los datos, la revisión no encontró problemas estructurales: la numeración coincide con la versión consolidada oficial y los estados están etiquetados. Los únicos hallazgos son los siete temas pendientes de clasificación y una observación de mantenimiento: conviene dejar la fecha de versión visible en el pie (ya está en el encabezado) y anotar la fuente de cada reforma, para que la próxima actualización de la ley sea una operación de datos y no de reescritura."),
]));

/* 6. Plan */
cuerpo.push(h1("6. Plan de implementación sugerido"));
cuerpo.push(body([
  t("El orden propuesto ejecuta primero lo que corrige defectos visibles, después lo que habilita difusión, y deja el pulido para el final. Cada fase produce un archivo entregable y verificable con las mismas pruebas de navegador que se usaron en esta auditoría, de modo que el progreso sea comprobable. La tabla 3 detalla las fases con sus mejoras y su esfuerzo estimado."),
]));
cuerpo.push(caption("Tabla 3: fases de implementación con esfuerzo estimado"));
cuerpo.push(tabla(
  ["Fase", "Mejoras", "Contenido", "Esfuerzo est."],
  [14, 12, 56, 18],
  [
    ["A", "M1, M3, M10", "Correcciones de interacción: resaltado con tildes, límite de tiempo IA, compartir en ficha", "3–4 horas"],
    ["B", "M2, M4, M5", "Navegación y control: deep-links con copiar enlace, «ir a artículo», filtro solo vigentes", "6–9 horas"],
    ["C", "M6, M7, M8", "Publicación: PWA instalable, Open Graph y JSON-LD, estilos de impresión", "4–6 horas"],
    ["D", "M9, M11, M12", "Pulido: ARIA de pestañas, temas pendientes, minificación", "3–6 horas"],
  ]
));
cuerpo.push(body([
  t("Dos notas de planificación. Primera: la fase B es la que requiere más cuidado, porque el enrutamiento por fragmentos toca la apertura de fichas, las pestañas y la búsqueda a la vez; conviene implementarla detrás de pruebas manuales repetidas de cada ruta y dejar el comportamiento actual como respaldo si el fragmento está vacío. Segunda: las mejoras de la fase C dependen del despliegue del sitio, que en este momento está a la espera de renovar las credenciales de publicación; pueden ejecutarse antes y quedar listas, pero su verificación final solo es posible con el sitio en línea."),
]));
cuerpo.push(body([
  t("El esfuerzo total estimado es de 16 a 25 horas, equivalente a dos a tres jornadas de trabajo concentrado. Las estimaciones asumen que no se cambia el marco tecnológico: todo se implementa en la misma plantilla HTML y el mismo script generador que hoy producen la página y la APK."),
]));

/* 7. Conclusión */
cuerpo.push(h1("7. Conclusión y próximos pasos"));
cuerpo.push(body([
  t("El sitio del Código Municipal está en buena base: funciona sin errores, sus datos son correctos y verificables, y su formato de archivo único sigue siendo la decisión correcta para este contenido. Las mejoras necesarias no son de reconstrucción sino de completar el circuito que la publicación abrió: que el resaltado vea las tildes, que cada artículo tenga una dirección propia, que las consultas de IA tengan un final garantizado y que el sitio publicado se instale y se comparta con la presentación que corresponde a un recurso legal."),
]));
cuerpo.push(body([
  t("El próximo paso concreto es ejecutar la fase A, que en una jornada elimina el defecto más visible y blinda la experiencia de IA. Hecho eso, la fase B añade el comportamiento que más cambia el uso cotidiano —compartir y llegar directo a un artículo—, y las fases C y D quedan atadas a la publicación y al pulido. Al terminar cada fase se recomienda repetir la prueba móvil, la búsqueda con tildes y la verificación de la firma de la APK para asegurar que el archivo local y la app permanecen alineados."),
]));

/* ---------- ensamblado ---------- */
const pgSize = { width: 11906, height: 16838 };
const pgMargin = { top: 1440, bottom: 1440, left: 1701, right: 1417 };
const piePagina = new Footer({
  children: [new Paragraph({
    alignment: AlignmentType.CENTER,
    children: [new TextRun({ children: [PageNumber.CURRENT], size: 18, color: "808080", font: FONT })],
  })],
});
const cabecera = new Header({
  children: [new Paragraph({
    alignment: AlignmentType.CENTER,
    border: { bottom: { style: BorderStyle.SINGLE, size: 2, color: P.table.innerLine, space: 4 } },
    children: [new TextRun({ text: "Informe de mejoras · Código Municipal de Costa Rica", size: 18, color: "808080", font: FONT })],
  })],
});

const doc = new Document({
  styles: {
    default: {
      document: {
        run: { font: { ascii: "Times New Roman" }, size: 24, color: "000000" },
        paragraph: { spacing: { line: 312 } },
      },
      heading1: {
        run: { font: { ascii: "Times New Roman" }, size: 32, bold: true, color: P.primary },
        paragraph: { spacing: { before: 360, after: 160, line: 312 }, outlineLevel: 0 },
      },
      heading2: {
        run: { font: { ascii: "Times New Roman" }, size: 28, bold: true, color: P.primary },
        paragraph: { spacing: { before: 240, after: 120, line: 312 }, outlineLevel: 1 },
      },
    },
  },
  sections: [
    { /* Sección 1: portada */
      properties: { page: { size: pgSize, margin: { top: 0, bottom: 0, left: 0, right: 0 } } },
      children: buildCoverR1({
        title: "Mejoras del Sitio Web",
        subtitle: "Código Municipal de Costa Rica · Ley N.º 7794 — página autónoma, búsqueda con IA y app Android",
        englishLabel: "SITE IMPROVEMENT REPORT",
        metaLines: [
          "Proyecto: código-municipal-cr",
          "Fecha de la auditoría: 5 de diciembre de 2025",
          "Alcance: interfaz, búsqueda con IA, accesibilidad, datos y despliegue",
          "Método: revisión de código, pruebas en navegador y análisis de datos",
        ],
        footerLeft: "Informe técnico de auditoría",
        footerRight: "diciembre de 2025",
        palette: P,
      }),
    },
    { /* Sección 2: contenido (sin pie de página — numeración opcional) */
      properties: { type: SectionType.NEXT_PAGE, page: { size: pgSize, margin: pgMargin } },
      children: [
        new Paragraph({
          alignment: AlignmentType.CENTER, spacing: { before: 480, after: 360 },
          children: [new TextRun({ text: "Contenido", bold: true, size: 32, color: P.primary, font: FONT })],
        }),
        new TableOfContents("Tabla de contenido", { hyperlink: true, headingStyleRange: "1-2" }),
        new Paragraph({
          spacing: { before: 200 },
          children: [new TextRun({
            text: "Nota: esta tabla de contenido se genera mediante códigos de campo. Para actualizar los números de página tras editar el documento, haga clic derecho sobre la tabla y elija «Actualizar campos».",
            italics: true, size: 18, color: "888888", font: FONT,
          })],
        }),
      ],
    },
    { /* Sección 3: cuerpo */
      properties: {
        type: SectionType.NEXT_PAGE,
        page: { size: pgSize, margin: pgMargin, pageNumbers: { start: 1, formatType: NumberFormat.DECIMAL } },
      },
      headers: { default: cabecera },
      footers: { default: piePagina },
      children: cuerpo,
    },
  ],
});

Packer.toBuffer(doc).then(function (buf) {
  const out = "/home/z/my-project/download/informe-mejoras-sitio.docx";
  fs.writeFileSync(out, buf);
  console.log("OK", out, buf.length, "bytes");
});
