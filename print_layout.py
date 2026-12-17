import pymupdf


def make_a4_4(source):
    width, height = pymupdf.paper_size("a4")
    w, h = width / 2, height / 2
    labels = []
    express_pages = []

    for i, page in enumerate(source):
        text = page.get_text().lower()
        pw, ph = page.rect.width, page.rect.height

        # Определяем Express-накладные
        if (
            page.rotation == 0
            and abs(pw - 1860) < 2
            and abs(ph - 2631) < 2
            and "дата доставки (план)" in text
            and "на товар" in text
        ):
            express_pages.append(i)
            continue

        # Проверяем формат страницы
        if (
            page.rotation != 0
            or abs(pw - width) > 2
            or abs(ph - height) > 2
        ):
            raise ValueError(
                f"Страница {i + 1}: неизвестный формат."
            )

        # Проверяем границы разделения
        for area in (
            pymupdf.Rect(pw / 2 - 2, 0, pw / 2 + 2, ph),
            pymupdf.Rect(0, ph / 2 - 2, pw, ph / 2 + 2),
        ):
            pix = page.get_pixmap(
                matrix=pymupdf.Matrix(2, 2),
                clip=area,
                colorspace=pymupdf.csGRAY
            )

            if min(pix.samples) < 245:
                raise ValueError(
                    f"Страница {i + 1}: содержимое на линии разреза."
                )

        # Извлекаем накладные
        count = 0

        for k in range(4):
            x = k % 2 * pw / 2
            y = k // 2 * ph / 2

            clip = pymupdf.Rect(
                x, y, x + pw / 2, y + ph / 2
            )

            pix = page.get_pixmap(
                matrix=pymupdf.Matrix(2, 2),
                clip=clip,
                colorspace=pymupdf.csGRAY
            )

            if min(pix.samples) >= 245:
                continue

            if page.get_text(clip=clip).lower().count(
                "план дата доставки"
            ) != 1:
                raise ValueError(
                    f"Страница {i + 1}: неизвестный блок накладной."
                )

            labels.append((i, clip))
            count += 1

        if not count:
            raise ValueError(
                f"Страница {i + 1}: накладные не найдены."
            )

    # Создаём итоговый PDF
    with pymupdf.open() as result:

        # Размещаем по 4 накладные на А4
        for j, (i, clip) in enumerate(labels):
            if j % 4 == 0:
                sheet = result.new_page(
                    width=width,
                    height=height
                )

            x = j % 2 * w
            y = j % 4 // 2 * h

            target = pymupdf.Rect(
                x, y, x + w, y + h
            )

            sheet.show_pdf_page(
                target,
                source,
                i,
                clip=clip
            )

        # Express размещаем на отдельных страницах
        for i in express_pages:
            sheet = result.new_page(
                width=width,
                height=height
            )

            sheet.show_pdf_page(
                sheet.rect,
                source,
                i
            )

        if not len(result):
            raise ValueError("Накладные не найдены.")

        return result.tobytes(), len(result)