from openbb import obb

def get_seeking_alpha_summary(ticker: str) -> dict:
    """
    Fetch summary data for a ticker from Seeking Alpha via OpenBB.
    Returns a dictionary of relevant metrics.
    """
    try:
        # Try direct attribute
        summary = obb.seeking_alpha.summary(ticker)
        return summary
    except AttributeError:
        try:
            # Try extension attribute
            summary = obb.extension.seeking_alpha.summary(ticker)
            return summary
        except Exception as e:
            print(f"OpenBB Seeking Alpha error for {ticker}: {e}")
            return {}
    except Exception as e:
        print(f"OpenBB Seeking Alpha error for {ticker}: {e}")
        return {}