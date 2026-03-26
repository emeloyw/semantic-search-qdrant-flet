import flet as ft


class SearchUI:
    def __init__(
        self,
        page: ft.Page,
        search_service,
        collection_name: str,
        embedding_size: int,
        top_k: int,
    ):
        self.url_launcher = ft.UrlLauncher()
        self.page = page
        self.search_service = search_service
        self.collection_name = collection_name
        self.embedding_size = embedding_size
        self.top_k = top_k

        self.PRIMARY_COLOR = "#4361ee"
        self.ACCENT_COLOR = "#4cc9f0"
        self.SUCCESS_COLOR = "#4ade80"
        self.WARNING_COLOR = "#f59e0b"
        self.DANGER_COLOR = "#ef4444"
        self.BG_LIGHT = "#f8fafc"
        self.BG_CARD = "#ffffff"
        self.TEXT_PRIMARY = "#1e293b"
        self.TEXT_SECONDARY = "#64748b"
        self.BORDER_COLOR = "#e2e8f0"

        self.text_results_table = self.create_styled_table()
        self.category_results_table = self.create_styled_table()

        self.loading_indicator = ft.ProgressRing(
            width=20,
            height=20,
            stroke_width=2,
            color=self.PRIMARY_COLOR,
            visible=False,
        )

        self.query_input = ft.TextField(
            label="Введите поисковый запрос",
            hint_text="Например: New Zealand botanists",
            width=500,
            height=56,
            prefix_icon=ft.Icons.SEARCH,
            border_color=self.BORDER_COLOR,
            focused_border_color=self.PRIMARY_COLOR,
            focused_border_width=2,
            cursor_color=self.PRIMARY_COLOR,
            text_size=14,
            content_padding=ft.padding.only(left=16, top=0, right=16, bottom=0),
            border_radius=12,
            color=self.TEXT_PRIMARY,
            bgcolor=self.BG_CARD,
        )

        self.vector_selector = ft.Dropdown(
            width=220,
            label="Тип поиска",
            options=[
                ft.dropdown.Option("text", text="Смысловой поиск (text)"),
                ft.dropdown.Option("category", text="Категориальный поиск (category)"),
            ],
            value="text",
            border_color=self.BORDER_COLOR,
            focused_border_color=self.PRIMARY_COLOR,
            focused_border_width=2,
            text_size=14,
            border_radius=12,
            color=self.TEXT_PRIMARY,
            bgcolor=self.BG_CARD,
        )

    async def open_url(self, url: str):
        await self.url_launcher.launch_url(url)

    def create_styled_table(self):
        return ft.DataTable(
            columns=[
                ft.DataColumn(
                    ft.Text("Score", weight=ft.FontWeight.W_600, size=12),
                    numeric=True,
                ),
                ft.DataColumn(
                    ft.Text("Category", weight=ft.FontWeight.W_600, size=12)
                ),
                ft.DataColumn(
                    ft.Text("Text Snippet", weight=ft.FontWeight.W_600, size=12)
                ),
                ft.DataColumn(
                    ft.Text("Link", weight=ft.FontWeight.W_600, size=12)
                ),
            ],
            rows=[],
            border=ft.border.all(1, self.BORDER_COLOR),
            border_radius=12,
            heading_row_color=self.PRIMARY_COLOR + "15",
            heading_row_height=48,
            divider_thickness=0,
            horizontal_lines=ft.border.BorderSide(0.5, self.BORDER_COLOR),
            column_spacing=20,
            show_checkbox_column=False,
        )

    def show_snackbar(self, message: str, color: str | None = None):
        self.page.snack_bar = ft.SnackBar(
            ft.Text(message, color=ft.Colors.WHITE),
            bgcolor=color or self.PRIMARY_COLOR,
            duration=2000,
        )
        self.page.snack_bar.open = True
        self.page.update()

    def update_datatable(self, table: ft.DataTable, data: list[dict], vector_type: str):
        table.rows.clear()

        if not data:
            table.rows.append(
                ft.DataRow(
                    cells=[
                        ft.DataCell(ft.Text("-")),
                        ft.DataCell(ft.Text("Нет данных")),
                        ft.DataCell(
                            ft.Text(
                                "Попробуйте другой запрос",
                                color=self.TEXT_SECONDARY,
                                italic=True,
                            )
                        ),
                        ft.DataCell(ft.Text("-")),
                    ]
                )
            )
        else:
            for item in data:
                score_value = float(item["score"])

                if score_value > 0.8:
                    score_color = self.SUCCESS_COLOR
                elif score_value > 0.5:
                    score_color = self.WARNING_COLOR
                else:
                    score_color = self.TEXT_SECONDARY

                category_bgcolor = (
                    self.ACCENT_COLOR + "20"
                    if vector_type == "text"
                    else self.PRIMARY_COLOR + "20"
                )

                category_text = ft.Container(
                    content=ft.Text(
                        item["category"],
                        size=12,
                        weight=ft.FontWeight.W_500,
                    ),
                    padding=ft.padding.symmetric(horizontal=8, vertical=4),
                    border_radius=6,
                    bgcolor=category_bgcolor,
                )

                text_snippet = ft.Text(
                    value=item["text"],
                    size=12,
                    color=self.TEXT_PRIMARY,
                    tooltip=item["text"],
                )

                link_control = ft.TextButton(
                    content=ft.Row(
                        [
                            ft.Icon(
                                ft.Icons.OPEN_IN_NEW,
                                size=14,
                                color=self.PRIMARY_COLOR,
                            ),
                            ft.Text(
                                "Открыть",
                                size=12,
                                color=self.PRIMARY_COLOR,
                            ),
                        ],
                        spacing=4,
                    ),
                    tooltip=f"Открыть: {item['url']}",
                    on_click=lambda e, url=item["url"]: self.page.run_task(self.open_url, url),
                )

                table.rows.append(
                    ft.DataRow(
                        cells=[
                            ft.DataCell(
                                ft.Text(
                                    item["score"],
                                    size=12,
                                    weight=ft.FontWeight.W_600,
                                    color=score_color,
                                )
                            ),
                            ft.DataCell(category_text),
                            ft.DataCell(text_snippet),
                            ft.DataCell(link_control),
                        ]
                    )
                )

        table.update()

    def clear_search(self, e=None):
        self.query_input.value = ""
        self.query_input.update()

        self.text_results_table.rows.clear()
        self.category_results_table.rows.clear()

        self.text_results_table.update()
        self.category_results_table.update()

        self.show_snackbar("Поиск очищен", self.TEXT_SECONDARY)

    def copy_query(self, e, query: str):
        self.query_input.value = query
        self.query_input.update()
        self.show_snackbar(f"Запрос '{query}' подставлен", self.ACCENT_COLOR)
        self.run_search()

    def run_search(self, e=None):
        query = self.query_input.value.strip()
        vector = self.vector_selector.value

        if not query:
            self.show_snackbar("Введите запрос для поиска", self.DANGER_COLOR)
            return

        self.loading_indicator.visible = True
        self.page.update()

        try:
            results = self.search_service.search(query, vector)
        except Exception as ex:
            self.loading_indicator.visible = False
            self.page.update()
            self.show_snackbar(f"Ошибка поиска: {ex}", self.DANGER_COLOR)
            return

        if vector == "text":
            self.update_datatable(self.text_results_table, results, "text")
            self.update_datatable(self.category_results_table, [], "category")
        else:
            self.update_datatable(self.category_results_table, results, "category")
            self.update_datatable(self.text_results_table, [], "text")

        self.loading_indicator.visible = False
        self.page.update()
        self.show_snackbar(f"Найдено результатов: {len(results)}", self.SUCCESS_COLOR)

    def build(self):
        self.page.title = "Qdrant Vector Search Explorer"
        self.page.vertical_alignment = ft.MainAxisAlignment.START
        self.page.horizontal_alignment = ft.CrossAxisAlignment.CENTER
        self.page.scroll = ft.ScrollMode.AUTO
        self.page.theme_mode = ft.ThemeMode.LIGHT
        self.page.padding = 20
        self.page.spacing = 16
        self.page.bgcolor = self.BG_LIGHT

        search_button = ft.Button(
            content="Найти",
            icon=ft.Icons.SEARCH,
            height=56,
            width=120,
            bgcolor=self.PRIMARY_COLOR,
            color=ft.Colors.WHITE,
            on_click=self.run_search,
        )

        header = ft.Container(
            content=ft.Column(
                [
                    ft.Row(
                        [
                            ft.Icon(ft.Icons.ANALYTICS, size=40, color=self.PRIMARY_COLOR),
                            ft.Column(
                                [
                                    ft.Text(
                                        "Qdrant Vector Search Explorer",
                                        size=28,
                                        weight=ft.FontWeight.BOLD,
                                        color=self.TEXT_PRIMARY,
                                    ),
                                    ft.Text(
                                        "Поиск по смысловому и категориальному сходству",
                                        size=14,
                                        color=self.TEXT_SECONDARY,
                                    ),
                                ],
                                spacing=0,
                            ),
                        ],
                        spacing=16,
                    ),
                    ft.Divider(height=20, color=ft.Colors.TRANSPARENT),
                    ft.Row(
                        [
                            ft.Container(
                                content=ft.Row(
                                    [
                                        ft.Icon(ft.Icons.INFO, size=16, color=self.ACCENT_COLOR),
                                        ft.Text(
                                            f"Коллекция: {self.collection_name} | "
                                            f"Размер вектора: {self.embedding_size} | "
                                            f"Лимит: {self.top_k}",
                                            size=12,
                                            color=self.TEXT_SECONDARY,
                                        ),
                                    ]
                                ),
                                padding=ft.padding.symmetric(horizontal=12, vertical=6),
                                border_radius=8,
                                bgcolor=self.BG_CARD,
                                border=ft.border.all(1, self.BORDER_COLOR),
                            )
                        ]
                    ),
                ],
                spacing=0,
            ),
            margin=ft.margin.only(bottom=24),
        )

        search_card = ft.Card(
            content=ft.Container(
                content=ft.Column(
                    [
                        ft.Text(
                            "Параметры поиска",
                            size=18,
                            weight=ft.FontWeight.BOLD,
                            color=self.TEXT_PRIMARY,
                        ),
                        ft.Divider(height=20, color=ft.Colors.TRANSPARENT),
                        ft.Row(
                            [
                                self.vector_selector,
                                self.query_input,
                                ft.Column(
                                    [
                                        search_button,
                                        ft.Container(height=4),
                                        ft.Row(
                                            [
                                                self.loading_indicator,
                                                ft.IconButton(
                                                    icon=ft.Icons.CLEAR_ALL,
                                                    icon_color=self.TEXT_SECONDARY,
                                                    tooltip="Очистить всё",
                                                    on_click=self.clear_search,
                                                    icon_size=20,
                                                ),
                                            ],
                                            spacing=8,
                                        ),
                                    ],
                                    horizontal_alignment=ft.CrossAxisAlignment.CENTER,
                                ),
                            ],
                            alignment=ft.MainAxisAlignment.START,
                        ),
                    ]
                ),
                padding=24,
            ),
            elevation=4,
            shape=ft.RoundedRectangleBorder(radius=12),
            width=self.page.width - 40,
        )

        example_queries = [
            "New Zealand botanists",
            "Saturn's largest moon",
            "physicist and astronomer",
            "scientific journals",
            "machine learning algorithms",
            "quantum physics theories",
        ]

        buttons = []
        for q in example_queries:
            buttons.append(
                ft.Button(
                    content=q,
                    height=36,
                    bgcolor=self.PRIMARY_COLOR + "10",
                    color=self.PRIMARY_COLOR,
                    on_click=lambda e, query=q: self.copy_query(e, query),
                )
            )

        examples_card = ft.Card(
            content=ft.Container(
                content=ft.Column(
                    [
                        ft.Text(
                            "Примеры запросов",
                            size=16,
                            weight=ft.FontWeight.BOLD,
                            color=self.TEXT_PRIMARY,
                        ),
                        ft.Text(
                            "Нажмите для быстрого поиска",
                            size=12,
                            color=self.TEXT_SECONDARY,
                        ),
                        ft.Row(buttons[:3], spacing=8, wrap=False),
                        ft.Row(buttons[3:], spacing=8, wrap=False),
                    ],
                    spacing=8,
                ),
                padding=20,
            ),
            elevation=2,
            shape=ft.RoundedRectangleBorder(radius=12),
            width=self.page.width - 40,
        )

        def create_result_card(title: str, icon: str, color: str, table: ft.DataTable, vector_type: str):
            return ft.Card(
                content=ft.Container(
                    content=ft.Column(
                        [
                            ft.Row(
                                [
                                    ft.Container(
                                        content=ft.Icon(icon, size=24, color=color),
                                        padding=10,
                                        border_radius=8,
                                        bgcolor=color + "20",
                                    ),
                                    ft.Column(
                                        [
                                            ft.Text(
                                                title,
                                                size=18,
                                                weight=ft.FontWeight.BOLD,
                                                color=self.TEXT_PRIMARY,
                                            ),
                                            ft.Text(
                                                f"Поиск по вектору: {vector_type}",
                                                size=12,
                                                color=self.TEXT_SECONDARY,
                                            ),
                                        ],
                                        spacing=2,
                                    ),
                                ]
                            ),
                            ft.Divider(height=16),
                            ft.Container(
                                content=ft.Column([table], scroll=ft.ScrollMode.AUTO),
                                height=400,
                            ),
                        ]
                    ),
                    padding=20,
                ),
                elevation=4,
                shape=ft.RoundedRectangleBorder(radius=12),
                expand=True,
            )

        text_result_card = create_result_card(
            title="Смысловой поиск",
            icon=ft.Icons.TEXT_FIELDS,
            color=self.ACCENT_COLOR,
            table=self.text_results_table,
            vector_type="text",
        )

        category_result_card = create_result_card(
            title="Категориальный поиск",
            icon=ft.Icons.CATEGORY,
            color=self.PRIMARY_COLOR,
            table=self.category_results_table,
            vector_type="category",
        )

        self.page.add(
            header,
            search_card,
            examples_card,
            ft.Row(
                [
                    text_result_card,
                    category_result_card,
                ],
                spacing=16,
                expand=True,
            ),
        )