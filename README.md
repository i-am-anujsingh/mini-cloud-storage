# Mini Cloud Storage

A lightweight cloud storage application built using Python, Flask, and SQLite. It provides APIs for uploading, listing, downloading, streaming, and deleting files, with file metadata stored in a SQLite database and uploaded files organized into user-specific directories.

## User Interface

User interface for uploading and maintaining uploaded files.
*AI Generated*

![USER INTERFACE](assests/mini_cloud_storage_user_interface.png)

## Features

- Upload single or multiple files.
- Organize uploaded files into user-specific folders.
- Generate unique identifiers for uploaded files.
- Store file metadata in an SQLite database.
- List stored files and retrieve their metadata.
- Download files using their unique identifiers.
- Stream files with basic HTTP byte-range support.
- Delete files from storage and remove their database records.
- Support cross-origin requests using Flask-CORS.
- Serve an optional HTML client interface.
- Configure a maximum request size of 10 GB.

## Technologies Used

- **Programming Language:** Python
- **Backend Framework:** Flask
- **Database:** SQLite
- **Database Connectivity:** Python `sqlite3` module
- **File Handling:** Python `os`, `uuid`, and `mimetypes` modules
- **Security Utilities:** Werkzeug
- **Cross-Origin Resource Sharing:** Flask-CORS

## Project Structure

```
cloud-storage/
├── app.py                  # Flask application and API routes
├── cloudstorage.html       # Optional web client
├── mydatabase.db           # SQLite database (generated at runtime)
├── cloud_uploads/          # Uploaded files (generated at runtime)
├── requirements.txt        # Python dependencies
└── README.md
```

## Getting Started

### Prerequisites

- Python 3.10 or newer.
- `pip` (Python package installer).

### 1. Clone the repository

```
git clone <repository-url>
```

### 2. Navigate to the project directory

```
cd cloud-storage
```

### 3. Create a virtual environment

```
python -m venv .venv
```

Activate it on Windows:

```
.venv\Scripts\Activate.ps1
```

On macOS or Linux:

```
source .venv/bin/activate
```

### 4. Install dependencies

Then install the packages:

```
pip install -r requirements.txt
```

### 5. Run the application

Save the provided Python code as `app.py`, or use the filename you actually chose.

```
python app.py
```

The server runs at:

```
http://localhost:5000
```

The application initializes the SQLite database and creates the upload directory automatically.

## API Endpoints

| Method   | Endpoint                | Description                                                                      |
| -------- | ----------------------- | -------------------------------------------------------------------------------- |
| `GET`    | `/`                     | Serves the HTML client if available; otherwise displays a server status message. |
| `POST`   | `/upload`               | Uploads one or more files.                                                       |
| `GET`    | `/files`                | Retrieves file metadata.                                                         |
| `GET`    | `/download/<file_uuid>` | Downloads a file.                                                                |
| `GET`    | `/stream/<file_uuid>`   | Streams a file and supports basic byte-range requests.                           |
| `DELETE` | `/delete/<file_uuid>`   | Deletes a file and its database record.                                          |

### Upload Files

Send a `POST` request to `/upload` using `multipart/form-data`. The file field can be named `file` or `filename`.

An optional `X-User` header specifies the folder name associated with the upload. If omitted, the application uses `anonymous`.

### List Files

Send a `GET` request to `/files`.

- Use the `owner` query parameter to filter files by owner.
- Without an owner, the API returns up to 200 recent records.

### Download and Stream Files

Use the file UUID returned by the upload endpoint to access the corresponding download or stream endpoint.

The stream endpoint supports basic byte-range requests for partial file retrieval.

### Delete Files

Send a `DELETE` request to `/delete/<file_uuid>` to remove the corresponding file and its metadata record.

## Configuration

The application uses the following configuration values:

| Setting       | Default             | Purpose                                    |
| ------------- | ------------------- | ------------------------------------------ |
| `UPLOAD_DIR`  | `cloud_uploads`     | Directory for stored files.                |
| `MAX_BYTES`   |  1 GB               | Maximum request size accepted by Flask.    |
| `CLIENT_FILE` | `cloudstorage.html` | Optional HTML client filename.             |
| `DB_FILE`     | `mydatabase.db`     | SQLite database filename.                  |
| Server port   | `5000`              | Port used by the Flask development server. |

## Security Considerations

This project is a learning-oriented implementation and requires additional security work before public or production deployment.

- **Authentication and authorization:** The `X-User` header is not authentication. A client can supply another user's name, and the current download, stream, and delete endpoints do not enforce file ownership.
- **File access:** Add proper authentication and ownership checks before allowing users to list, download, stream, or delete files.
- **Upload limits:** The 10 GB request limit is configurable, but actual capacity also depends on server, proxy, and storage limits.
- **File streaming:** Validate byte-range requests, including malformed ranges and requests beyond the file size.
- **Error handling:** Ensure failed uploads do not leave orphaned files or incomplete database records.
- **Debug mode:** Disable Flask debug mode when deploying beyond local development.
- **Deployment:** Use a production-ready WSGI server and configure HTTPS when exposing the application over a network.

## Future Improvements

- Implement secure user authentication and authorization.
- Add file ownership checks to every file-related endpoint.
- Add upload progress and improved large-file handling.
- Implement robust HTTP range requests and streaming.
- Add file search, filtering, and pagination.
- Support configurable storage locations.
- Add file size quotas and storage usage reporting.
- Implement file integrity checks and cleanup of orphaned files.
- Add automated tests and structured logging.
- Improve the client interface and error reporting.

## Author

**Anuj Singh**

BCA Student | Software Developer | AI/ML Learner

## Connect With Me

- **LinkedIn:** [ianujsingh](https://linkedin.com/in/ianujsingh)
- **GitHub:** [i-am-anujsingh](https://github.com/i-am-anujsingh)

---

This project explores file handling, REST API development, database integration, and file streaming using Python and Flask.