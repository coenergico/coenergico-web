# Sitio web CoenergiCo: MVP (fase 1)

Esta es la primera versión del sitio. Se construyó según el *Plan de implementación* y usa los datos del *Portafolio de productos 2026*.

## Cómo verlo
Abra `sitio/index.html` con doble clic. Funciona sin internet, aunque las tipografías se cargan desde Google Fonts.

## Qué incluye
| Página | Estado |
|---|---|
| Inicio, Nosotros, Contacto | Listas, con datos reales del portafolio |
| Productos: catálogo con buscador y filtros, y 38 fichas técnicas | Listo |
| Cotización: lista de productos y formulario que arma la solicitud y la envía por WhatsApp o por correo a ventas@ | Listo |
| Brochure: versión web y PDF liviano de 1,9 MB (el original pesa 29 MB) | Listo |
| Documentos: repositorio con filtros; el área privada queda para la fase 2 | Listo; faltan los documentos |
| Proyectos | **Contenido de MUESTRA**: reemplazar en `fuente/datos/proyectos.json` |
| Lotes de material eléctrico (compraventa de remates, desmontes y excedentes) | **Contenido de MUESTRA**: reemplazar en `fuente/datos/lotes.json`. El formulario «Vender / comprar un lote» ya funciona |
| Política de tratamiento de datos | Borrador: falta la revisión jurídica y la fecha de vigencia |

También incluye SEO técnico: metadatos, Open Graph, datos estructurados schema.org (Organization y Product), `sitemap.xml`, `robots.txt` y `llms.txt` para buscadores con IA. Tiene modo oscuro automático, diseño responsivo y botón flotante de WhatsApp.

## Cómo editar el contenido
1. Edite los archivos de `fuente/datos/`:
   - `empresa.json`: teléfonos, correos y cifras
   - `productos.json`: productos y fichas
   - `categorias.json`
   - `proyectos.json`
   - `lotes.json`
   - `documentos.json`
2. Ejecute `python fuente/build.py`. Necesita Python 3 y regenera todas las páginas de `sitio/`.
3. Las fotos de productos van en `sitio/assets/img/p/` en formato `.webp`. El campo `imagen` del JSON lleva el nombre del archivo sin la extensión.

## Cómo publicarlo
Suba la carpeta `sitio/` a un hosting estático, por ejemplo Cloudflare Pages, Netlify o Vercel. El plan gratuito alcanza para este MVP. Después apunte el dominio `coenergico.com` al hosting.

## Fase 2 (según el plan)
- CMS para editar sin JSON (Payload)
- Formularios conectados a un CRM
- Área privada del repositorio con usuarios y roles
- Mapa de lotes
- Asistente con IA
- Certificados RETIE descargables en cada ficha
