from __future__ import annotations

import re
from typing import Dict, List
from datetime import datetime, timedelta

from sqlalchemy import select

from .database import Base, SessionLocal, engine
from .models import Destination, Package, PackageDetail, PackageFaq, PackageImage, Departure, Extra, Activity, PackageActivity

# Dataset adaptado desde src/data/data.js con URLs públicas
RAW_PACKAGES: List[Dict] = [
    {
        "title": "Mirador Las Vizcachas, Rari",
        "place": "Chile",
        "region": "Maule",
        "city": "Colbún",
        "commune": "Colbún",
        "price_cents": 58000,
        "currency": "CLP",
        "summary": "Camino de raíces hacia el Cerro Las Vizcachas desde Rari, bosque nativo y miradores.",
        "hero_image_url": "https://images.unsplash.com/photo-1529927056801-06e3d1d5845f?auto=format&fit=crop&w=1600&q=80",
        "map_embed": "https://www.google.com/maps/embed?pb=!1m18!1m12!1m3!1d31870.732227859546!2d-71.477!3d-35.744!2m3!1f0!2f0!3f0!3m2!1i1024!2i768!4f13.1!3m3!1m2!1s0x96659c7f5a6a77a3%3A0x5a3b58f42d806021!2sRari%2C%20Colb%C3%BAn%2C%20Maule!5e0!3m2!1ses-419!2scl!4v1712444400000!5m2!1ses-419!2scl",
        "gallery": [
            "https://images.unsplash.com/photo-1505852679233-d9fd70aff56d?auto=format&fit=crop&w=1200&q=80",
            "https://images.unsplash.com/photo-1502082553048-f009c37129b9?auto=format&fit=crop&w=1200&q=80",
            "https://images.unsplash.com/photo-1500530855697-b586d89ba3ee?auto=format&fit=crop&w=1200&q=80",
            "https://images.unsplash.com/photo-1508264165352-258859e62245?auto=format&fit=crop&w=1200&q=80",
            "https://images.unsplash.com/photo-1469474968028-56623f02e42e?auto=format&fit=crop&w=1200&q=80",
        ],
        "extras": [
            {"name": "Almuerzo parrillada", "price_cents": 1999000, "per_person": True},
            {"name": "Bata de baño", "price_cents": 800000, "per_person": True},
        ],
        "details": [
            {"name": "Duración", "title": "5 Horas"},
            {"name": "Tipo", "title": "Aventura"},
            {"name": "Grupos", "title": "20 Personas"},
            {"name": "Idioma", "title": "Español"},
            {"name": "US$50 por persona", "title": "1 Día"},
        ],
        "faqs": [
            {"question": "¿Cómo funciona?", "answer": "Existen muchas variantes de pasajes de Lorem Ipsum disponibles, pero la mayoría han sufrido algún tipo de alteración."},
            {"question": "¿Necesito un diseñador para usar Chile-Turismo.cl?", "answer": "Existen muchas variantes de pasajes de Lorem Ipsum disponibles, pero la mayoría han sufrido algún tipo de alteración."},
            {"question": "¿Qué debo hacer para comenzar a vender?", "answer": "Existen muchas variantes de pasajes de Lorem Ipsum disponibles, pero la mayoría han sufrido algún tipo de alteración."},
            {"question": "¿Qué sucede cuando recibo un pedido?", "answer": "Existen muchas variantes de pasajes de Lorem Ipsum disponibles, pero la mayoría han sufrido algún tipo de alteración."},
            {"question": "¿Cómo funciona?", "answer": "Existen muchas variantes de pasajes de Lorem Ipsum disponibles, pero la mayoría han sufrido algún tipo de alteración."},
        ],
        "activities": ["Caminata", "Mirador", "Trekking"],
    },
    {
        "title": "Parque Nacional Torres del Paine",
        "place": "Chile",
        "region": "Magallanes",
        "city": "Torres del Paine",
        "commune": "Torres del Paine",
        "price_cents": 120000,
        "currency": "CLP",
        "summary": "Circuito con miradores, lagos turquesa y navegación Lago Grey en Torres del Paine.",
        "hero_image_url": "https://images.unsplash.com/photo-1508264165352-258859e62245?auto=format&fit=crop&w=1600&q=80",
        "map_embed": "https://www.openstreetmap.org/export/embed.html?bbox=-73.5%2C-51.4%2C-72.5%2C-50.8&layer=mapnik&marker=-51.148%2C-72.999",
        "gallery": [
            "https://images.unsplash.com/photo-1500530855697-b586d89ba3ee?auto=format&fit=crop&w=1200&q=80",
            "https://images.unsplash.com/photo-1505852679233-d9fd70aff56d?auto=format&fit=crop&w=1200&q=80",
            "https://images.unsplash.com/photo-1502082553048-f009c37129b9?auto=format&fit=crop&w=1200&q=80",
            "https://images.unsplash.com/photo-1469474968028-56623f02e42e?auto=format&fit=crop&w=1200&q=80",
        ],
        "extras": [
            {"name": "Box lunch", "price_cents": 1299000, "per_person": True},
            {"name": "Traslado aeropuerto", "price_cents": 2599000, "per_person": False},
        ],
        "details": [
            {"name": "Duración", "title": "8 Horas"},
            {"name": "Tipo", "title": "Trekking / Navegación"},
            {"name": "Grupos", "title": "12 Personas"},
            {"name": "Idioma", "title": "Español / Inglés"},
            {"name": "Incluye", "title": "Traslados + Box lunch"},
        ],
        "faqs": [
            {"question": "¿El tour se suspende por clima?", "answer": "Puede reprogramarse según viento y lluvia; avisamos con anticipación si hay cierre de senderos."},
            {"question": "¿Requiere experiencia previa?", "answer": "Hay rutas para principiantes y tramos exigentes; te ayudamos a elegir el nivel adecuado."},
            {"question": "¿Qué debo llevar?", "answer": "Ropa en capas, cortaviento, protector solar, botella reutilizable y calzado de trekking."},
            {"question": "¿Incluye entradas al parque?", "answer": "Podemos gestionar el ticket CONAF; consúltanos para incorporarlo en la reserva."},
            {"question": "¿Hay opciones vegetarianas?", "answer": "Sí, el box lunch se adapta a preferencias o restricciones avisando con anticipación."},
        ],
        "activities": ["Trekking", "Navegación", "Miradores"],
    },
    {
        "title": "Argentina + Termas Cacheuta",
        "place": "Argentina",
        "region": "Mendoza",
        "city": "Cacheuta",
        "commune": "Luján de Cuyo",
        "price_cents": 189990,
        "currency": "CLP",
        "summary": "Escapada a Mendoza con Termas de Cacheuta, city tour y gastronomía local.",
        "hero_image_url": "https://images.unsplash.com/photo-1526772662000-3f88f10405ff?auto=format&fit=crop&w=1600&q=80",
        "map_embed": "https://www.openstreetmap.org/export/embed.html?bbox=-69.12%2C-32.99%2C-69.03%2C-32.93&layer=mapnik&marker=-32.966%2C-69.08",
        "gallery": [
            "https://images.unsplash.com/photo-1526772662000-3f88f10405ff?auto=format&fit=crop&w=1200&q=80",
            "https://images.unsplash.com/photo-1508264165352-258859e62245?auto=format&fit=crop&w=1200&q=80",
            "https://images.unsplash.com/photo-1505852679233-d9fd70aff56d?auto=format&fit=crop&w=1200&q=80",
        ],
        "extras": [
            {"name": "Parrillada libre", "price_cents": 1999000, "per_person": True},
            {"name": "Traslado hotel", "price_cents": 1599000, "per_person": False},
        ],
        "details": [
            {"name": "Duración", "title": "3 días / 2 noches"},
            {"name": "Tipo", "title": "Relajo + City tour"},
            {"name": "Grupos", "title": "25 Personas"},
            {"name": "Idioma", "title": "Español"},
            {"name": "Promoción", "title": "Reserva con 50% y paga resto en efectivo"},
        ],
        "faqs": [
            {"question": "¿Qué debo llevar?", "answer": "CI o Pasaporte, ropa de baño, toalla o bata (opcional $8.000), bloqueador y calzado cómodo."},
            {"question": "¿Las termas están incluidas?", "answer": "Sí, el ticket de ingreso a Termas de Cacheuta está incluido en el paquete."},
            {"question": "¿El almuerzo está incluido?", "answer": "No, es un extra opcional: parrillada libre por $19.990 pagada en efectivo."},
            {"question": "¿Se puede pagar en cuotas?", "answer": "Puedes reservar con el 50% y saldar en efectivo el día del viaje."},
            {"question": "¿Horarios de salida?", "answer": "Salida viernes, regreso domingo; salidas confirmadas 26-28 diciembre y todos los viernes de enero y febrero (confirmar cupo)."},
        ],
        "activities": ["Termas", "City tour", "Gastronomía"],
    },
    {
        "title": "Museum of Modern Art",
        "place": "USA",
        "price_cents": 5800,
        "currency": "USD",
        "summary": "Visita al MoMA con obras emblemáticas y recorrido guiado.",
        "hero_image_url": "https://images.unsplash.com/photo-1460661419201-fd4cecdf8a8b?auto=format&fit=crop&w=1600&q=80",
        "gallery": [],
        "details": [],
        "faqs": [],
    },
    {
        "title": "Peek Mountain View",
        "place": "Bali",
        "price_cents": 5800,
        "currency": "USD",
        "summary": "Excursión a miradores de montaña en Bali con vistas panorámicas.",
        "hero_image_url": "https://images.unsplash.com/photo-1494472155656-f34e81b17ddc?auto=format&fit=crop&w=1600&q=80",
        "gallery": [],
        "details": [],
        "faqs": [],
    },
    {
        "title": "Hot Baloon Journey",
        "place": "Bangkok",
        "price_cents": 5800,
        "currency": "USD",
        "summary": "Paseo en globo aerostático con vistas de Bangkok.",
        "hero_image_url": "https://images.unsplash.com/photo-1469474968028-56623f02e42e?auto=format&fit=crop&w=1600&q=80",
        "gallery": [],
        "details": [],
        "faqs": [],
    },
    {
        "title": "Orca Camp Kayaking Trip",
        "place": "Singapore",
        "price_cents": 5800,
        "currency": "USD",
        "summary": "Aventura en kayak con campamento y observación marina.",
        "hero_image_url": "https://images.unsplash.com/photo-1507525428034-b723cf961d3e?auto=format&fit=crop&w=1600&q=80",
        "gallery": [],
        "details": [],
        "faqs": [],
    },
    {
        "title": "Caño Cristales River Trip",
        "place": "Thailand",
        "price_cents": 5800,
        "currency": "USD",
        "summary": "Tour al río multicolor Caño Cristales.",
        "hero_image_url": "https://images.unsplash.com/photo-1433838552652-f9a46b332c40?auto=format&fit=crop&w=1600&q=80",
        "gallery": [],
        "details": [],
        "faqs": [],
    },
    {
        "title": "Osa Peninsula to Dominical",
        "place": "Pattaya",
        "price_cents": 5800,
        "currency": "USD",
        "summary": "Ruta costera con playas y selva.",
        "hero_image_url": "https://images.unsplash.com/photo-1507525428034-b723cf961d3e?auto=format&fit=crop&w=1600&q=80",
        "gallery": [],
        "details": [],
        "faqs": [],
    },
    {
        "title": "History of The Emporer",
        "place": "Lakshadweep",
        "price_cents": 5800,
        "currency": "USD",
        "summary": "Recorrido histórico guiado.",
        "hero_image_url": "https://images.unsplash.com/photo-1500530855697-b586d89ba3ee?auto=format&fit=crop&w=1600&q=80",
        "gallery": [],
        "details": [],
        "faqs": [],
    },
    {
        "title": "Wildness of Paris",
        "place": "Paris",
        "price_cents": 5800,
        "currency": "USD",
        "summary": "Explora la naturaleza y parques de París.",
        "hero_image_url": "https://images.unsplash.com/photo-1502602898657-3e91760cbb34?auto=format&fit=crop&w=1600&q=80",
        "gallery": [],
        "details": [],
        "faqs": [],
    },
    {
        "title": "The Hills and Mountains",
        "place": "London",
        "price_cents": 5800,
        "currency": "USD",
        "summary": "Tour de colinas y miradores alrededor de Londres.",
        "hero_image_url": "https://images.unsplash.com/photo-1521292270410-a8c07b8d7cde?auto=format&fit=crop&w=1600&q=80",
        "gallery": [],
        "details": [],
        "faqs": [],
    },
]


def slugify(value: str) -> str:
    value = value.lower()
    value = re.sub(r"[^a-z0-9\\s-]", "", value)
    value = re.sub(r"[\\s_-]+", "-", value).strip("-")
    return value


def main() -> None:
    Base.metadata.create_all(bind=engine)
    session = SessionLocal()

    try:
        existing_destinations = {
            d.name.lower(): d for d in session.scalars(select(Destination)).all()
        }
        packages_by_slug = {
            p.slug: p for p in session.scalars(select(Package)).all()
        }

        for pkg in RAW_PACKAGES:
            extras = pkg.get("extras") or [{"name": "Almuerzo", "price_cents": 1500000, "per_person": True}]
            default_activities = ["Caminata", "Almuerzo", "Trekking"]
            dest_name = pkg["place"]
            destination = existing_destinations.get(dest_name.lower())
            if destination is None:
                destination = Destination(
                    name=dest_name,
                    country=dest_name,
                    region=pkg.get("region"),
                    city=pkg.get("city"),
                    commune=pkg.get("commune"),
                    summary=None,
                    hero_image_url=None,
                )
                session.add(destination)
                session.flush()
                existing_destinations[dest_name.lower()] = destination
            else:
                # actualizar región/ciudad/comuna si no estaban seteadas
                if not destination.region and pkg.get("region"):
                    destination.region = pkg.get("region")
                if not destination.city and pkg.get("city"):
                    destination.city = pkg.get("city")
                if not destination.commune and pkg.get("commune"):
                    destination.commune = pkg.get("commune")

            slug = slugify(pkg["title"])
            existing_package = packages_by_slug.get(slug)
            activity_names = pkg.get("activities") or default_activities

            if existing_package:
                # update basic fields
                existing_package.title = pkg["title"]
                existing_package.summary = pkg.get("summary")
                existing_package.price_cents = int(pkg["price_cents"])
                existing_package.currency = pkg.get("currency", "USD")
                if existing_package.deposit_percent_default is None:
                    existing_package.deposit_percent_default = pkg.get("deposit_percent_default", 50 if existing_package.currency == "CLP" else 100)
                if pkg.get("hero_image_url"):
                    existing_package.hero_image_url = pkg.get("hero_image_url")
                existing_package.map_embed = pkg.get("map_embed")
                existing_package.destination_id = destination.id

                if not existing_package.images:
                    print(f"Adding images to existing package: {slug}")
                    pos = 1
                    if pkg.get("hero_image_url"):
                        existing_package.images.append(
                            PackageImage(
                                url=pkg["hero_image_url"],
                                alt_text=pkg["title"],
                                position=pos,
                            )
                        )
                        pos += 1
                    for url in pkg.get("gallery", []):
                        existing_package.images.append(
                            PackageImage(
                                url=url,
                                alt_text=pkg["title"],
                                position=pos,
                            )
                        )
                        pos += 1

                if not existing_package.details:
                    print(f"Adding details to existing package: {slug}")
                    for idx, d in enumerate(pkg.get("details", []), start=1):
                        existing_package.details.append(
                            PackageDetail(
                                name=d["name"],
                                title=d["title"],
                                position=idx,
                            )
                        )

                if not existing_package.faqs:
                    print(f"Adding FAQs to existing package: {slug}")
                    for idx, f in enumerate(pkg.get("faqs", []), start=1):
                        existing_package.faqs.append(
                            PackageFaq(
                                question=f["question"],
                                answer=f["answer"],
                                position=idx,
                            )
                        )

                if not session.query(Extra).filter(Extra.package_id == existing_package.id).first():
                    for extra in extras:
                        session.add(
                            Extra(
                                package_id=existing_package.id,
                                departure_id=None,
                                name=extra["name"],
                                price_cents=int(extra["price_cents"]),
                                per_person=extra.get("per_person", True),
                            )
                        )

                # Actividades
                if activity_names:
                    for act_name in activity_names:
                        act = session.query(Activity).filter(Activity.name == act_name).first()
                        if not act:
                            act = Activity(name=act_name)
                            session.add(act)
                            session.flush()
                        if act not in existing_package.activities:
                            existing_package.activities.append(act)

                print(f"Updated: {pkg['title']} ({slug})")
                # asegurar salidas
                ensure_departures(session, existing_package)
                continue

            package = Package(
                destination_id=destination.id,
                title=pkg["title"],
                slug=slug,
                summary=pkg.get("summary"),
                price_cents=int(pkg["price_cents"]),
                currency=pkg.get("currency", "USD"),
                deposit_percent_default=pkg.get("deposit_percent_default", 50 if pkg.get("currency", "USD") == "CLP" else 100),
                hero_image_url=pkg.get("hero_image_url"),
                map_embed=pkg.get("map_embed"),
                available_slots=None,
                start_date=None,
                end_date=None,
                is_active=True,
            )

            # Gallery / hero as PackageImage position 1
            images = pkg.get("gallery", [])
            pos = 1
            if pkg.get("hero_image_url"):
                package.images.append(
                    PackageImage(
                        url=pkg["hero_image_url"],
                        alt_text=pkg["title"],
                        position=pos,
                    )
                )
                pos += 1
            for url in images:
                package.images.append(
                    PackageImage(
                        url=url,
                        alt_text=pkg["title"],
                        position=pos,
                    )
                )
                pos += 1

            for idx, d in enumerate(pkg.get("details", []), start=1):
                package.details.append(
                    PackageDetail(
                        name=d["name"],
                        title=d["title"],
                        position=idx,
                    )
                )

            for idx, f in enumerate(pkg.get("faqs", []), start=1):
                package.faqs.append(
                    PackageFaq(
                        question=f["question"],
                        answer=f["answer"],
                        position=idx,
                    )
                )

            session.add(package)
            session.flush()
            packages_by_slug[slug] = package
            if activity_names:
                for act_name in activity_names:
                    act = session.query(Activity).filter(Activity.name == act_name).first()
                    if not act:
                        act = Activity(name=act_name)
                        session.add(act)
                        session.flush()
                    package.activities.append(act)
            for extra in extras:
                session.add(
                    Extra(
                        package_id=package.id,
                        departure_id=None,
                        name=extra["name"],
                        price_cents=int(extra["price_cents"]),
                        per_person=extra.get("per_person", True),
                    )
                )
            ensure_departures(session, package)
            print(f"Inserted: {pkg['title']} ({slug})")

        session.commit()
        print("Seed completado.")
    finally:
        session.close()


def ensure_departures(session, package: Package):
    """Crea salidas de viernes a domingo para enero y febrero (año actual o siguiente)."""
    existing = session.query(Departure).filter(Departure.package_id == package.id).all()
    existing_starts = {dep.start_date.date() for dep in existing}

    today = datetime.utcnow().date()
    year = today.year if today.month <= 2 else today.year + 1
    months = [1, 2]

    for month in months:
        # Recorre todos los días del mes y crea salidas viernes-domingo
        day = 1
        while True:
            try:
                current = datetime(year, month, day).date()
            except ValueError:
                break  # fin de mes
            if current.weekday() == 4:  # 0 lunes, 4 viernes
                start_date = current
                end_date = current + timedelta(days=2)  # domingo
                if start_date not in existing_starts:
                    dep = Departure(
                        package_id=package.id,
                        start_date=datetime.combine(start_date, datetime.min.time()),
                        end_date=datetime.combine(end_date, datetime.min.time()),
                        capacity_total=20,
                        capacity_reserved=0,
                        price_cents=package.price_cents,
                        deposit_percent=package.deposit_percent_default or 50,
                        is_active=True,
                    )
                    session.add(dep)
                    existing_starts.add(start_date)
            day += 1


if __name__ == "__main__":
    main()
