
ALLOWED_OPERATIONS = {
    "count",
    "sum",
    "average",
    "minimum",
    "maximum",
    "top",
    "correlation"
}


def validate_query_plan(df, plan):

    operation = plan.get("operation")

    if operation not in ALLOWED_OPERATIONS:
        raise ValueError("Unsupported query operation.")

    if operation == "count":
        return

    if operation == "correlation":
        return

    column = plan.get("column")

    if column not in df.columns:
        raise ValueError("Invalid column selected by AI.")

    numeric_operations = {
        "sum",
        "average",
        "correlation"
    }

    if operation in numeric_operations:
        if not __import__("pandas").api.types.is_numeric_dtype(
            df[column]
        ):
            raise ValueError("Selected column must be numeric.")

    if operation == "top":

        group_by = plan.get("group_by")

        if group_by not in df.columns:
            raise ValueError("Invalid grouping column.")

        if not __import__("pandas").api.types.is_numeric_dtype(
            df[column]
        ):
            raise ValueError("Aggregation column must be numeric.")

        limit = plan.get("limit", 10)

        if not isinstance(limit, int) or not 1 <= limit <= 50:
            raise ValueError("Invalid result limit.")
