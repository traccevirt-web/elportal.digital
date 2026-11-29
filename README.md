# Portales de México — v1

Una base, tres portales: `/ixtapa/`, `/acapulco/`, `/lzc/`, con selector en `/`.
Estático (GitHub Pages) + Supabase (datos) + GitHub Actions (noticias automáticas). Cero servidores propios.

## Despliegue (en este orden)
1. **Supabase**: crea proyecto → SQL Editor → pega `supabase/schema.sql` → Run.
2. Authentication > Users: crea tu usuario; copia su UUID y ejecuta el `insert into users ... 'admin'` del final del SQL.
3. `assets/config.js`: pega `url` y la clave **anon** (nunca la service_role).
4. **GitHub**: repo nuevo (sugerido: uno propio de Portales, no mezclarlo con otros proyectos) → sube todo → Settings > Pages > rama main, carpeta root.
5. Secrets del repo (Settings > Secrets > Actions): `SUPABASE_URL` y `SUPABASE_SERVICE_KEY`. Actions > noticias-automaticas > Run workflow.
6. **Fuentes**: Panel `/admin/` > Fuentes: agrega RSS locales por ciudad (nombre, url, ciudad, categoría, palabras clave opcionales). Verifica que cada medio permita usar su RSS.
7. **Dominio**: Pages > Custom domain. Subdominios opcionales (ixtapa.dominio.com…): cada uno apunta al mismo repo y se declaran en `config.js > links`.
8. **Anuncios**: `adsense` + `adslots` en config.js. Banners propios: Panel > Publicidad (slots: top, mid, side, bottom).

## Cómo funciona
- Noticia manual (Panel > Noticias, `is_manual` sí) siempre aparece arriba de las automáticas; entre manuales manda `priority`.
- Clima en vivo (Open-Meteo, sin llave). Noticias automáticas cada 30 min con fuente visible y enlace al original.
- Negocio: `template` 1 o 2, `plan` free/pago y `modules` (JSON) activan funciones: `{"whatsapp":1,"reservations":1,"gallery":1,"events":1,"facebook":1,"links":1,"promos":1}`. Plan free: logo, 5 fotos, mapa, horarios, teléfono, sin botones.
- Dueños: usuario con `role=owner` y `owner_id` en su negocio edita contenido; plan/módulos solo los cambia el admin al cobrar.
- Mapa LYNK: campo `lynk_url` de cada negocio (hoy mapa OSM embebido + enlace).

## Pendiente (v2)
Panel propio del dueño (hoy edita desde /admin con permisos limitados), subida de imágenes a Supabase Storage (hoy se pega URL), popup promocional, cobros automáticos, logos PNG originales (están en assets/logos; la web usa logo en CSS igual para las tres ciudades).
