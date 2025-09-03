# ReportMailer Class Documentation

## Overview
The `ReportMailer` class is designed to facilitate sending emails with attached Excel reports and HTML-based email templates. It includes methods to generate an Excel report in memory based on data and send it to specified recipients. It also uses SMTP with SSL for secure email sending.

## Dependencies
- `dataclasses`: For creating the `ReportMailer` class.
- `logging`: For logging errors and information.
- `smtplib`: For sending emails.
- `email.message.EmailMessage`: For creating and sending email messages.
- `datetime`: For handling date and time.
- `pytz`: For time zone handling.
- `pandas`: For data manipulation and creating Excel reports.
- `io`: For working with in-memory file streams.

## Configuration Constants
- `SMTP_SERVER`: The SMTP server address used for email sending (default: `smtp.gmail.com`).
- `SMTP_PORT`: The SMTP port used for secure connections (default: `465`).
- `EMAIL_ADDRESS`: The sender's email address.
- `EMAIL_PASSWORD`: The password or App Password for the email account.
- `log`: Logger instance used for logging error and informational messages (default is `app.log`).

## Methods

### `send_email(self, recipients, subject, excel_file=None)`
Sends an email with a subject and an optional Excel attachment. If no Excel file is provided, it will send an email using an HTML template.

#### Parameters:
- `recipients` (list): A list of email addresses to which the email will be sent.
- `subject` (str): The subject of the email.
- `excel_file` (optional, file-like object): A file object containing an Excel file to be attached to the email. If `None`, no attachment is sent.

#### Process:
- Reads an HTML template from the `App/Utils/template/` directory.
- Replaces `{1}` with the current year in the HTML template.
- If an Excel file is provided, it is attached to the email as a `.xlsx` file.
- Sends the email using `smtplib.SMTP_SSL` with authentication.

#### Exceptions:
- If an error occurs during email sending, it will be logged using the `Logger`.

### `generate_excel_in_memory(self, data)`
Generates an Excel report in memory based on the provided data and creates a column chart visualizing data consumption per SIM card.

#### Parameters:
- `data` (list of dicts): A list containing the data to be included in the report. Each dictionary should have keys like `"id"` and `"bytes"`.

#### Process:
- Converts the input data into a `pandas.DataFrame`.
- Renames columns to `"Id SIM"` and `"Data Consumption"`.
- Creates an Excel file in memory using `pandas.ExcelWriter`.
- Adds a chart visualizing data consumption per SIM.
- Returns the Excel file as an in-memory file (`io.BytesIO`).

#### Exceptions:
- If an error occurs during file generation, it will be logged using the `Logger`.


# DataReport Class Documentation

## Overview
The `DataReport` class is designed to fetch, process, and filter data usage reports from an API. It interacts with an endpoint to gather usage data, processes it by filtering out SIM cards with usage below a given threshold, and returns a report.

## Dependencies
- `dataclasses`: Used for creating the `DataReport` class and its fields.
- `logging`: For logging messages, including errors and info.
- `typing`: For type annotations.
- `datetime`: For managing date and time, especially the filtering based on a previous date.
- `aiohttp`: For making asynchronous HTTP requests to the API endpoint.
- `asyncio`: For handling asynchronous tasks and retries.

## Configuration Constants
- `time_zone`: The time zone for the data report.
- `headers`: The HTTP headers used for the API request.
- `URL_ENDPOIND`: The base URL endpoint for fetching usage data.
- `UMBRAL`: The threshold for filtering SIM card usage (in bytes).
- `session`: A variable for storing the `aiohttp` session (default is `None`).
- `day_prior_to_current_date`: A `datetime` field representing the date one day before the current date.
- `total_list`: A list where all fetched usage data will be stored.
- `retries`: The number of retries allowed in case of failed requests (default is `20`).
- `exist_next_page`: A boolean flag to check if there are more pages of data to retrieve (default is `-True`).
- `log`: A `Logger` instance for logging events (default is `"app.log"`).

## Methods

### `__fetch_data_usage(self) -> list`
Fetches the usage data from the API endpoint asynchronously.

#### Process:
- Constructs the URL for the API request, including the filter for the previous day's usage.
- Sends the request and checks if there are more pages of data.
- If there are more pages, it continues fetching data until there are no more.
- Returns the fetched data in the form of a list.

#### Exceptions:
- Catches `aiohttp.ClientError` exceptions and retries the request a specified number of times if an error occurs.

### `__process_usage_data(self, unique_usage: list) -> list`
Processes the fetched usage data, filters it based on the given threshold (`UMBRAL`), and aggregates usage per SIM.

#### Parameters:
- `unique_usage` (list): The list of usage data to be processed.

#### Process:
- Aggregates data usage per SIM card (`sim_id`).
- Filters the SIM cards that exceed the usage threshold (`UMBRAL`).
- Returns the filtered data as a list of dictionaries containing `id` and `bytes`.

### `get_report(self)`
The main method that fetches and processes the report data asynchronously.

#### Process:
- Initiates an `aiohttp.ClientSession` for making API requests.
- Calls `__fetch_data_usage` to retrieve the usage data.
- Removes duplicate entries from the data.
- Calls `__process_usage_data` to filter and process the usage data.
- Returns the final report.

#### Exceptions:
- Logs any exceptions encountered during the process using the `Logger`.



# LoadData Class Documentation

## Overview
The `LoadData` class is designed to load configuration settings from environment variables using the `python-dotenv` package. It retrieves default or custom configuration values related to an API endpoint, time settings, and email recipients. The class provides a structured approach to loading and storing these settings into an object.

## Dependencies
- `dataclasses`: For creating the `LoadData` class and its fields.
- `dotenv`: For loading environment variables from a `.env` file.
- `os`: For accessing environment variables and default values.

## Configuration Constants
The `LoadData` class has the following configuration fields, which can either be initialized with default values or loaded from environment variables:

- `URL_ENDPOIND`: The API endpoint URL (default: an empty string).
- `TIME_ZONE`: The time zone for scheduling (default: an empty string).
- `UMBRAL`: A threshold value (default: 0).
- `HOUR`: The hour part of a time setting (default: 8).
- `MINUTE`: The minute part of a time setting (default: 0).
- `SECOND`: The second part of a time setting (default: 0).
- `MILLISECONDS`: The milliseconds part of a time setting (default: 0).
- `API_KEY`: The API key required for accessing the service (default: an empty string).
- `EMAIL_RECIPIENTS`: A comma-separated string of email recipients (default: an empty string).

## Methods

### `__post_init__(self)`
The `__post_init__` method is automatically called after the class is initialized. It loads the environment variables using the `load_dotenv` method and updates the class fields with the corresponding values. If a value is not found in the environment variables, the default value specified in the class definition is used.

#### Process:
- Loads environment variables from a `.env` file.
- Updates each class attribute with the corresponding environment variable value or defaults to the provided default values.

### `_get_int_from_env(self, key: str, default: int) -> int`
This helper method attempts to fetch an integer value from the environment variables for a given key. If the value is found but not a valid integer, a warning is printed, and the default value is returned.

#### Parameters:
- `key` (str): The environment variable key to fetch.
- `default` (int): The default value to use if the environment variable is not found or is not a valid integer.

#### Returns:
- `int`: The integer value of the environment variable, or the default value if an error occurs.




# Report Generation Script Documentation

## Overview
This script fetches data usage reports from an API, processes the data, and sends the reports via email. It uses the `LoadData`, `DataReport`, and `ReportMailer` classes to fetch, process, and generate the report. The report is sent via email either as a simple message or as an Excel attachment.

## Dependencies
- `asyncio`: Used for managing asynchronous tasks, such as fetching data from the API.
- `datetime`: Used for handling date and time calculations, such as calculating the prior day.
- `logging`: Used for logging errors and information.
- `pytz`: Used for time zone handling.
- `App.Utils.email.ReportMailer`: A class that handles the email sending process.
- `App.Utils.load_data.LoadData`: A class that loads configuration data from environment variables.
- `App.Reports.data_reports.DataReport`: A class that fetches and processes data usage from the API.
- `App.Utils.logger.Logger`: A custom logger class used for logging events.

## Constants
- `COLOMBIA_TZ`: The timezone for Colombia, retrieved from the `LoadData` class (`TIME_ZONE`).
- `log`: A `Logger` instance used to log errors to `app.log`.

## Functions

### `get_reports()`
Fetches the data usage report, processes it, and sends the result by email.

#### Process:
1. Initializes the `LoadData` class to retrieve configuration values from environment variables.
2. Calculates the current date and the date for the previous day (`day_prior`).
3. Creates headers for the API request, including the `API_KEY` from `LoadData`.
4. Initializes the `DataReport` class and retrieves the data usage report for the previous day.
5. Initializes the `ReportMailer` class to handle email sending.
6. If no data is returned (`list_total` is empty or `None`), sends an email without an attachment.
7. If data is available, generates an Excel file in memory and sends it as an attachment.

#### Parameters:
- No parameters are passed to this function.

#### Exceptions:
- If any error occurs during the report generation or email sending process, the error is logged.


# Sim Class Documentation

## Overview
The `Sim` class is designed to handle the retrieval of SIM card labels from a remote API. It takes in a list of SIMs with their IDs and fetches the corresponding labels for each SIM. The class supports retries in case of request failures and uses the `aiohttp` library for making asynchronous HTTP requests.

## Dependencies
- `dataclasses`: For creating the `Sim` class and handling data fields.
- `logging`: For logging error and informational messages.
- `aiohttp`: For performing asynchronous HTTP requests.
- `asyncio`: For handling asynchronous operations and retries.
- `App.Utils.logger`: For the custom logger implementation.

## Configuration Constants
- `url`: The base URL of the API where SIM data is fetched from.
- `id_sims`: A list of dictionaries containing SIM IDs and other related data (e.g., `{'id': '001039682', 'bytes': 5321445}`).
- `headers`: The headers to be included in the HTTP requests.
- `log`: Logger instance used for logging error and informational messages (default is `app.log`).
- `retries`: The number of retry attempts in case of failure (default is 3).

## Methods

### `get_label(self)`
Fetches the label for each SIM card from the remote API and adds it to the respective SIM data.

#### Parameters:
- `None`: The method does not require any parameters as it works with the `id_sims` attribute initialized when the `Sim` object is created.

#### Process:
- If `id_sims` is `None` or an empty list, it returns an empty list.
- Sends an asynchronous HTTP GET request to the API endpoint `/sims/find?search={id}` using the `aiohttp` library.
- Parses the JSON response to retrieve the `"label"` for each SIM.
- Adds the `"Label"` field to the corresponding SIM dictionary.
- Implements a retry mechanism: If the request fails, the method will attempt to retry up to `retries` times before stopping.

#### Exceptions:
- If an error occurs during the HTTP request (e.g., network failure or bad response), the error is logged using the `Logger` instance.
- If the maximum number of retries is reached, the method logs the failure and returns the SIM data collected so far.

#### Example:
```python
sim = Sim(url="http://example.com", id_sims=[{'id': '001039682', 'bytes': 5321445}], headers={'Authorization': 'Bearer token'})
result = await sim.get_label()
# print(result)  # [{'id': '001039682', 'bytes': 5321445, 'Label': 'PRC-23-0046-Gradesa'}]



## Licence

Erco Energy 2025

