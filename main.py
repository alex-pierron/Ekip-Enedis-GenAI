from typing import List, Optional, Union
import pymysql
import csv
from dotenv import load_dotenv
import os
import pandas as pd
import re
import unicodedata

media_mapping = {
    "20 minutes": "20 minutes",
    "actu": "Actu",
    "bfm": "BFM",
    "bfm - grand lille": "BFM - Grand Lille",
    "bfm business": "BFM BUSINESS",
    "bfm grand lille": "BFM Grand Lille",
    "bfm lille": "BFM Lille",
    "bfm littoral": "BFM LITTORAL",
    "bfmtv grand lille": "BFMTV Grand Lille",
    "call magazine d'info locale": "CALL Magazine d'Info Locale",
    "canal fm": "Canal FM",
    "chantiersdefrance.fr": "Chantiersdefrance.fr",
    "cherie fm": "Cherie FM",
    "contact fm": "Contact FM",
    "croix du nord": "Croix du Nord",
    "croix du nord hebdomadaire chretien regional": "Croix du Nord hebdomadaire chrétien régional",
    "delta fm": "Delta FM",
    "du valenciennois": "Du Valenciennois",
    "echo de la lys": "Echo de la Lys",
    "eco 121": "ECO 121",
    "eco121": "Eco121",
    "energie-today": "Energie-today",
    "france 3": "France 3",
    "france 3 nord pas de calais": "France 3 Nord Pas de Calais",
    "france 3 npdc": "France 3 NPDC",
    "france bleu": "France Bleu",
    "france bleu france 3": "France Bleu/France 3",
    "france bleu nord": "France Bleu Nord",
    "france bleur": "France Bleu",
    "france info": "France Info",
    "france infos": "France Info",
    "horizon": "Horizon",
    "immodurable": "Immodurable",
    "indicateur des flandres": "Indicateur des Flandres",
    "jdl groupe": "JDL Groupe",
    "l'abeille de la ternoise": "L'Abeille de la Ternoise",
    "l'artois l'avenir": "L'Artois l'Avenir",
    "l'avenir de l' artois": "L'Avenir de l'Artois",
    "l'avenir de l'artois": "L'Avenir de l'Artois",
    "l'echo de la lys": "L'Echo de la Lys",
    "l'indacteur des flandres": "L'indicateur des Flandres",
    "l'independant": "L'Independant",
    "l'indicateur des flandres": "L'indicateur des Flandres",
    "l'indocateur des flandres la voix du nord": "L'indicateur des Flandres/La Voix du Nord",
    "l'observateur": "L'Observateur",
    "l'observateur de douaisis": "L'Observateur de Douaisis",
    "l'observateur de l'arrageois": "L'Observateur de l'Arrageois",
    "l'observateur de l'avesnois": "L'Observateur de l'Avesnois",
    "l'observateur douaisis": "L'Observateur de Douaisis",
    "l'observateur du cambresis": "L'Observateur du Cambrésis",
    "l'observateur du douaisis": "L'Observateur du Douaisis",
    "l'observateur du valenciennois": "L'Observateur du Valenciennois",
    "l'observatur de l'arrageois": "L'Observateur de l'Arrageois",
    "l'obvervateur du valenciennois": "L'Observateur du Valenciennois",
    "l'oservateur du cambresis": "L'Observateur du Cambrésis",
    "la gazette": "La Gazette",
    "la gazette nord - pas de calais": "La Gazette Nord - Pas de Calais",
    "la gazette nord pas de calais": "La Gazette Nord Pas de Calais",
    "la gazette nord-pas de calais": "La Gazette Nord-Pas de Calais",
    "la gazette npdc": "La Gazette NPDC",
    "la phare dunkerquois": "La Phare Dunkerquois",
    "la sambre la frontiere": "La Sambre la Frontière",
    "la semaine dans le boulonnais": "La Semaine dans le Boulonnais",
    "la voix du nord": "La Voix du Nord",
    "la voix du nord  nord eclair": "La Voix du Nord/Nord Eclair",
    "la voix du nord (2)": "La Voix du Nord",
    "la voix du nord contact fm": "La Voix du Nord/Contact FM",
    "la voix du nord france 3 npdc croix du nord": "La Voix du Nord/France 3 NPDC/Croix du Nord",
    "la voix du nord le courrier de fourmies l'observateur de l'avesnois": "La Voix du Nord/Le Courrier de Fourmies/L'Observateur de l'Avesnois",
    "la voix du nord nord eclair": "La Voix du Nord/Nord Eclair",
}


def split_column_by_delimiters(column: pd.Series, delimiters: List[str]) -> pd.Series:
    """
    Split the values in a column based on a list of delimiters.

    Args:
    column (pd.Series): The column to split.
    delimiters (list): A list of delimiters to use for splitting.

    Returns:
    pd.Series: The column with values split based on the delimiters.
    """

    # Create a regex pattern for the delimiters
    pattern = "|".join(map(re.escape, delimiters))

    # Split the column values only if the pattern matches; otherwise, keep as is
    return column.apply(
        lambda x: (
            re.split(pattern, x)
            if isinstance(x, str) and re.search(pattern, x)
            else [x]
        )
    )


# Function to connect to MySQL RDS
def connect_to_rds() -> Optional[pymysql.Connection]:
    # Load environment variables from .env file
    try:
        return pymysql.connect(
            host=os.getenv("RDS_HOST_WRITER"),
            user=os.getenv("RDS_USER"),
            password=os.getenv("RDS_PASSWORD"),
            database=os.getenv("RDS_DB"),
        )
    except pymysql.MySQLError as e:
        print(f"Error connecting to MySQL: {e}")
        return None


# Function to load CSV file into MySQL database
def load_csv_to_mysql(csv_file_path: Union[os.PathLike, str]) -> None:
    connection = connect_to_rds()
    if connection is None:
        print("Connection failed.")
        return

    cursor = connection.cursor()

    with open(csv_file_path, mode="r", encoding="utf-8") as file:
        csv_reader = csv.reader(file)

        next(csv_reader)  # Skip the header row

        for row in csv_reader:
            try:
                cursor.execute(
                    f"""
                    INSERT INTO {os.getenv("RDS_TABLE")} """
                    + """(date, territoire, sujet, theme, nb_articles, media, article, nuance, sentiment, factuel)
                    VALUES (%s, %s, %s, %s, %s, %s, %s, %s, %s, %s)
                    """,
                    row,
                )
            except pymysql.MySQLError as e:
                print(f"Error inserting row {row}: {e}")

        try:
            connection.commit()
            print("Data inserted successfully.")
        except pymysql.MySQLError as e:
            print(f"Error during commit: {e}")
        finally:
            cursor.close()
            connection.close()


def normalize(text: str) -> str:
    # Remove accents, lowercase, strip extra spaces
    text = unicodedata.normalize("NFKD", text).encode("ascii", "ignore").decode("utf-8")
    return text.lower().strip()


def explode_media_by_articles(
    df: pd.DataFrame, delimiters: List[str] = ["/", " et ", "+"]
) -> pd.DataFrame:

    df["media"] = split_column_by_delimiters(df["media"], delimiters=delimiters)
    df["media"] = df.apply(lambda row: row["media"][: row["nb_articles"]], axis=1)

    df.nb_articles = df.nb_articles // df["media"].apply(len)
    df = df.explode("media", ignore_index=True)

    df["media"] = df["media"].apply(normalize).map(media_mapping)

    return df


def explode_and_restructure_themes(
    df: pd.DataFrame, delimiters: List[str] = ["/"]
) -> pd.DataFrame:

    og_theme = df["theme"].copy()
    df["theme"] = df["theme"].str.replace(r"\s+", "_", regex=True)
    df["theme"] = split_column_by_delimiters(df["theme"], delimiters)

    df["theme"] = df.apply(
        lambda row: (
            (
                row["theme"][: row.nb_articles - 1]
                + ["/".join(row["theme"][row.nb_articles - 1 :])]
            )
            if len(row["theme"]) >= row.nb_articles
            else row["theme"]
        ),
        axis=1,
    )

    df.nb_articles = df.nb_articles // df["theme"].apply(len)

    df = df.explode("theme", ignore_index=True)

    return df


if __name__ == "__main__":
    load_dotenv()
    # Load your CSV file into a DataFrame
    df = pd.read_csv("Data_cleaned.csv")

    # Retext the columns
    df.rename(
        columns={
            "Date": "date",
            "Territoire": "territoire",
            "Sujet": "sujet",
            "Thème": "theme",
            "Nbre d'article": "nb_articles",
            "Média": "media",
            "Articles": "article",
            "Tonalité": "nuance",
        },
        inplace=True,
    )

    df.nb_articles = df.nb_articles.fillna(1).astype(int)

    df = explode_media_by_articles(df)

    df = explode_and_restructure_themes(df)

    # Clean the 'Tonalité' column
    df["nuance"] = df["nuance"].str.strip()  # Remove leading/trailing spaces
    df["nuance"] = df["nuance"].str.replace(
        r"\s+", " ", regex=True
    )  # Standardize internal spacing

    df["nuance"] = df["nuance"].map(
        {
            "factuel": False,
            "factuel négatif": False,
            "négatif": False,
            "positif": False,
            "factuel positif": False,
            "positif nuancé": True,
            "négatif nuancé": True,
        }
    )

    df["factuel"] = df["factuel"].astype(int)
    df["nuance"] = df["nuance"].astype(int)

    df["sentiment"] = df["sentiment"].map(
        {"neutre": "NEUTRAL", "positif": "POSITIVE", "negatif": "NEGATIVE"}
    )
    # Convert the "date" column to the desired format (e.g., YYYY-MM-DD)
    df["date"] = pd.to_datetime(df["date"], errors="coerce").dt.strftime("%Y-%m-%d")

    df.drop_duplicates(inplace=True)

    df = df.dropna(subset=["date"])

    # Check the updated DataFrame
    print(df.head())

    # If you want to save the updated DataFrame to a new CSV file
    df.to_csv("updated_file.csv", index=False)

    # Example usage
    load_csv_to_mysql("updated_file.csv")

    print("Process completed.")
