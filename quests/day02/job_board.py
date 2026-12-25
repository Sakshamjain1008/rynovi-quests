
"""
Day 2 · The job board bouncer

Job postings arrive from scrapers and forms, and they're messy.
Our job is to let valid postings in as clean Pydantic models
and reject invalid postings with clear error messages.

Run `python quest.py 2` after each TODO.
"""

from pydantic import (
    BaseModel,
    HttpUrl,
    Field,
    ValidationError,
    field_validator,
    model_validator,
)


class JobPosting(BaseModel):

    # TODO 2.1 · Define the fields of our job posting.

    # Required fields
    title: str
    company: str
    url: HttpUrl

    # Optional salary. It cannot be negative.
    # ge=0 means greater than or equal to zero.
    salary_lpa: float | None = Field(default=None, ge=0)

    # If remote is not provided, its default value is False.
    remote: bool = False

    # Location is optional at the field level.
    # Our model validator will enforce it for on-site jobs.
    location: str | None = None

    # TODO 2.2 · Clean up the title using a field validator.
    # Remove leading/trailing spaces and squash repeated spaces.
    # Example: "  ML   Engineer " becomes "ML Engineer".
    # Reject the title if it becomes empty after cleaning.

    @field_validator("title")
    @classmethod
    def clean_title(cls, value: str) -> str:

        # Split removes unnecessary whitespace.
        # Join puts exactly one space between words.
        value = " ".join(value.split())

        # Reject empty titles.
        if not value:
            raise ValueError("title can't be empty")

        # Return the cleaned title.
        return value

    # TODO 2.3 · Add a model validator.
    # An on-site job (remote=False) must have a location.
    # If location is missing, raise a ValueError.
    # Otherwise, return the validated model instance.

    @model_validator(mode="after")
    def validate_location(self) -> "JobPosting":

        # Check whether the job is on-site and location is missing.
        if not self.remote and not self.location:
            raise ValueError(
                "location is required for on-site jobs"
            )

        # Return the validated JobPosting object.
        return self


# TODO 2.4 · Validate every raw job posting.
# Return two lists:
# 1. valid_postings: Successfully validated JobPosting objects.
# 2. errors: One readable error message for each invalid record.
#
# Error format:
# "record {index}: {field}: {message}"
#
# The index starts from 0.
# Use the first validation error reported by Pydantic.
# If the error location is empty, use "posting" as the field name.

def parse_postings(
    raw: list[dict],
) -> tuple[list[JobPosting], list[str]]:

    # Store successfully validated job postings.
    valid_postings = []

    # Store error messages for invalid records.
    errors = []

    # enumerate() gives us both the index and the current record.
    for index, record in enumerate(raw):

        try:
            # Unpack the dictionary and create a Pydantic model.
            # Pydantic automatically validates all fields and validators.
            posting = JobPosting(**record)

            # If validation succeeds, store the posting.
            valid_postings.append(posting)

        except ValidationError as exc:

            # Get the first validation error reported by Pydantic.
            first_error = exc.errors()[0]

            # Get the location of the error.
            # Example: ("url",) or ("salary_lpa",).
            location = first_error["loc"]

            # Extract the field name.
            # If location is empty, use "posting".
            field = str(location[0]) if location else "posting"

            # Extract the human-readable error message.
            message = first_error["msg"]

            # Create the required error format and store it.
            errors.append(
                f"record {index}: {field}: {message}"
            )

    # Return both valid postings and error messages.
    return valid_postings, errors
