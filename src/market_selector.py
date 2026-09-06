"""
NSE Market Selector

Connects the NSE universe with the market data engine.
"""

import pandas as pd

from src.nse_universe import (
    get_nse_equities,
    get_nse_indices,
    search_equities,
    search_indices,
    nse_to_yahoo,
    index_to_yahoo,
)

from src.market_data import (
    get_market_data,
    validate_market_data,
)


# ============================================================
# SEARCH MARKET
# ============================================================

def search_market_assets(
    query: str,
    limit: int = 20
) -> pd.DataFrame:
    """
    Search both NSE stocks and NSE indices.

    Returns a single DataFrame suitable for
    displaying in a Streamlit selector.
    """

    query = str(query).strip()

    if not query:
        return pd.DataFrame(
            columns=[
                "Asset",
                "Type",
                "Company",
                "Yahoo Symbol",
            ]
        )

    # --------------------------------------------------------
    # Stocks
    # --------------------------------------------------------

    equities = search_equities(
        query=query,
        limit=max(limit, 100)
    )

    # --------------------------------------------------------
    # PRIORITIZE EXACT SYMBOL MATCHES
    # --------------------------------------------------------

    if not equities.empty:

        query_upper = query.upper().strip()

        def stock_match_score(row):

            symbol = str(
                row.get("SYMBOL", "")
            ).strip().upper()

            company = str(
                row.get("NAME OF COMPANY", "")
            ).strip().upper()

            # Highest priority:
            # exact stock symbol
            if symbol == query_upper:
                return 1000

            # Symbol starts with search
            if symbol.startswith(query_upper):
                return 800

            # Company name starts with search
            if company.startswith(query_upper):
                return 600

            # Search appears in symbol
            if query_upper in symbol:
                return 400

            # Search appears in company name
            if query_upper in company:
                return 200

            return 0

        equities = (
            equities
            .copy()
        )

        equities["_match_score"] = (
            equities.apply(
                stock_match_score,
                axis=1
            )
        )

        equities = (
            equities
            .sort_values(
                "_match_score",
                ascending=False
            )
            .drop(
                columns=["_match_score"]
            )
            .reset_index(drop=True)
        )

    stock_rows = []

    if not equities.empty:

        for _, row in equities.iterrows():

            symbol = str(
                row.get("SYMBOL", "")
            ).strip()

            company = str(
                row.get(
                    "NAME OF COMPANY",
                    ""
                )
            ).strip()

            if symbol:

                stock_rows.append(
                    {
                        "Asset": symbol,
                        "Type": "Stock",
                        "Company": company,
                        "Yahoo Symbol": nse_to_yahoo(
                            symbol
                        ),
                    }
                )

    # --------------------------------------------------------
    # Indices
    # --------------------------------------------------------

    indices = search_indices(
        query=query,
        limit=limit
    )

    index_rows = []

    if not indices.empty:

        possible_name_columns = [
            "index",
            "indexSymbol",
            "indexName",
        ]

        name_column = None

        for column in possible_name_columns:

            if column in indices.columns:

                name_column = column
                break

        if name_column:

            for _, row in indices.iterrows():

                index_name = str(
                    row.get(
                        name_column,
                        ""
                    )
                ).strip()

                yahoo_symbol = index_to_yahoo(
                    index_name
                )

                index_rows.append(
                    {
                        "Asset": index_name,
                        "Type": "Index",
                        "Company": "NSE Index",
                        "Yahoo Symbol": (
                            yahoo_symbol
                            if yahoo_symbol
                            else ""
                        ),
                    }
                )

    # --------------------------------------------------------
    # Combine
    # --------------------------------------------------------

    result = pd.DataFrame(
        stock_rows + index_rows
    )

    if result.empty:

        return pd.DataFrame(
            columns=[
                "Asset",
                "Type",
                "Company",
                "Yahoo Symbol",
            ]
        )

    return (
        result
        .drop_duplicates(
            subset=["Asset", "Type"]
        )
        .reset_index(drop=True)
    )


# ============================================================
# LOAD SELECTED ASSET
# ============================================================

def load_selected_asset(
    asset: str,
    asset_type: str,
    yahoo_symbol: str,
    period: str = "10y"
) -> pd.DataFrame:
    """
    Download/load historical data for
    the selected stock or index.
    """

    if not yahoo_symbol:

        return pd.DataFrame()

    data = get_market_data(
        symbol=yahoo_symbol,
        asset_type=asset_type,
        period=period
    )

    if not validate_market_data(data):

        return pd.DataFrame()

    return data


# ============================================================
# QUICK TEST
# ============================================================

if __name__ == "__main__":

    print(
        "\n"
        + "=" * 60
    )

    print(
        "MARKET SELECTOR TEST"
    )

    print(
        "=" * 60
    )

    # --------------------------------------------------------
    # Search RELIANCE
    # --------------------------------------------------------

    print(
        "\nSearching for RELIANCE..."
    )

    result = search_market_assets(
        "RELIANCE"
    )

    print(
        result.to_string(
            index=False
        )
    )

    # --------------------------------------------------------
    # Search NIFTY
    # --------------------------------------------------------

    print(
        "\nSearching for NIFTY..."
    )

    result = search_market_assets(
        "NIFTY"
    )

    print(
        result.head(20).to_string(
            index=False
        )
    )

    print(
        "\n"
        + "=" * 60
    )

    print(
        "TEST COMPLETE"
    )

    print(
        "=" * 60
    )