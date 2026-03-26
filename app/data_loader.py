from pathlib import Path
import pandas as pd


REQUIRED_COLUMNS = ("category", "text", "url")


class DataLoaderError(Exception):
    """Ошибка загрузки или валидации данных."""


class DataLoader:
    def __init__(self, data_file_path: str | Path, sample_size: int | None = None):
        self.data_file_path = Path(data_file_path)
        self.sample_size = sample_size

    def load_data(self) -> pd.DataFrame:
        self._validate_file_exists()

        try:
            df = pd.read_json(self.data_file_path, lines=True)
        except Exception as e:
            raise DataLoaderError(
                f"Не удалось загрузить файл '{self.data_file_path}': {e}"
            ) from e

        if self.sample_size is not None:
            df = df.head(self.sample_size)

        return df

    def validate_columns(self, df: pd.DataFrame) -> None:
        missing_columns = [col for col in REQUIRED_COLUMNS if col not in df.columns]
        if missing_columns:
            raise DataLoaderError(
                f"Отсутствуют обязательные колонки: {missing_columns}. "
                f"Найдены: {list(df.columns)}"
            )

    def clean_data(self, df: pd.DataFrame) -> pd.DataFrame:
        self.validate_columns(df)

        clean_df = df.copy()

        for col in REQUIRED_COLUMNS:
            clean_df[col] = clean_df[col].fillna("").astype(str).str.strip()

        clean_df["url"] = clean_df["url"].replace("", "#")

        clean_df = clean_df[
            (clean_df["text"] != "") &
            (clean_df["category"] != "")
        ]

        clean_df = clean_df[clean_df["text"].str.len() > 3]

        clean_df = clean_df.drop_duplicates(subset=["category", "text", "url"])
        clean_df = clean_df.reset_index(drop=True)
        clean_df["id"] = range(len(clean_df))

        return clean_df

    def load_and_clean(self) -> pd.DataFrame:
        df = self.load_data()
        return self.clean_data(df)

    def _validate_file_exists(self) -> None:
        if not self.data_file_path.exists():
            raise DataLoaderError(f"Файл не найден: {self.data_file_path}")
        if not self.data_file_path.is_file():
            raise DataLoaderError(f"Это не файл: {self.data_file_path}")