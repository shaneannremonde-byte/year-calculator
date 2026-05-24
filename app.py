from datetime import date, datetime
import calendar

from flask import Flask, render_template, request


app = Flask(__name__)


def parse_date(value: str):
    if not value:
        return None
    return datetime.strptime(value, "%Y-%m-%d").date()


def parse_year(value: str):
    if not value:
        return None
    year = int(value)
    if year < 1 or year > 9999:
        raise ValueError("Year must be between 1 and 9999.")
    return year


def count_leap_years_between(start: date, end: date) -> int:
    lower = min(start, end)
    upper = max(start, end)
    years = range(lower.year, upper.year + 1)
    return sum(1 for year in years if calendar.isleap(year))


def age_breakdown(birth_date: date, today: date):
    if birth_date > today:
        raise ValueError("Birth date cannot be in the future.")

    years = today.year - birth_date.year
    had_birthday = (today.month, today.day) >= (birth_date.month, birth_date.day)
    if not had_birthday:
        years -= 1

    total_days = (today - birth_date).days
    total_weeks = total_days // 7
    total_months = (today.year - birth_date.year) * 12 + (today.month - birth_date.month)
    if today.day < birth_date.day:
        total_months -= 1

    return {
        "title": "Age Calculation",
        "summary": f"Current age: {years} years",
        "details": [
            f"Total months: {total_months}",
            f"Total weeks: {total_weeks}",
            f"Total days: {total_days}",
            f"Leap years included: {count_leap_years_between(birth_date, today)}",
        ],
    }


def difference_breakdown(start_date: date, end_date: date):
    delta_days = abs((end_date - start_date).days)
    ordered_start = min(start_date, end_date)
    ordered_end = max(start_date, end_date)

    years = ordered_end.year - ordered_start.year
    if (ordered_end.month, ordered_end.day) < (ordered_start.month, ordered_start.day):
        years -= 1

    months = (ordered_end.year - ordered_start.year) * 12 + (ordered_end.month - ordered_start.month)
    if ordered_end.day < ordered_start.day:
        months -= 1

    status = "Elapsed time" if end_date >= start_date else "Countdown"

    return {
        "title": "Date Difference",
        "summary": f"{status}: {years} years",
        "details": [
            f"Total months: {abs(months)}",
            f"Total weeks: {delta_days // 7}",
            f"Total days: {delta_days}",
            f"Leap years included: {count_leap_years_between(start_date, end_date)}",
        ],
    }


def year_difference_breakdown(start_year: int, end_year: int):
    year_gap = abs(end_year - start_year)
    leap_years = sum(1 for year in range(min(start_year, end_year), max(start_year, end_year) + 1) if calendar.isleap(year))
    status = "Elapsed years" if end_year >= start_year else "Countdown years"

    return {
        "title": "Year Difference",
        "summary": f"{status}: {year_gap} years",
        "details": [
            f"Approximate months: {year_gap * 12}",
            f"Leap years included: {leap_years}",
            f"Start year: {start_year}",
            f"End year: {end_year}",
        ],
    }


@app.route("/", methods=["GET", "POST"])
def index():
    result = None
    error = None
    form_data = {
        "birth_date": "",
        "start_date": "",
        "end_date": "",
        "start_year": "",
        "end_year": "",
    }

    if request.method == "POST":
        form_data = {key: request.form.get(key, "").strip() for key in form_data}

        try:
            birth_date = parse_date(form_data["birth_date"]) if form_data["birth_date"] else None
            start_date = parse_date(form_data["start_date"]) if form_data["start_date"] else None
            end_date = parse_date(form_data["end_date"]) if form_data["end_date"] else None
            start_year = parse_year(form_data["start_year"]) if form_data["start_year"] else None
            end_year = parse_year(form_data["end_year"]) if form_data["end_year"] else None

            modes_selected = sum(
                [
                    bool(birth_date),
                    bool(start_date and end_date),
                    start_year is not None and end_year is not None,
                ]
            )

            if (start_date and not end_date) or (end_date and not start_date):
                error = "Enter both start and end dates for date comparison."
            elif (start_year is not None and end_year is None) or (start_year is None and end_year is not None):
                error = "Enter both start and end years for year comparison."
            elif modes_selected > 1:
                error = "Use one calculation mode at a time: birth date, two dates, or two years."
            elif birth_date:
                result = age_breakdown(birth_date, date.today())
            elif start_date and end_date:
                result = difference_breakdown(start_date, end_date)
            elif start_year is not None and end_year is not None:
                result = year_difference_breakdown(start_year, end_year)
            else:
                error = "Enter either a birth date, two full dates, or two years to calculate."
        except ValueError as exc:
            error = str(exc)

    return render_template("index.html", result=result, error=error, form_data=form_data, today=date.today())


if __name__ == "__main__":
    app.run(debug=True)
