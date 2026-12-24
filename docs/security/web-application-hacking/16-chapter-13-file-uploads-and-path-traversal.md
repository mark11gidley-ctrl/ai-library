# Chapter 13: File uploads and path traversal


Features that read and write files sit right on the boundary between the web application and the operating system. A file name taken from a request can walk out of its folder, an uploaded file can turn out to be code the server runs, and an archive can write files anywhere it likes. This chapter covers path traversal, file inclusion, unrestricted uploads and archive extraction.

## 13.1 Path traversal

Path traversal (also called directory traversal) happens when an application builds a file path from user input and the input contains `../` sequences that climb out of the intended folder:

```text
GET /download?file=../../../../etc/passwd
```

Filters that remove `../` or block slashes are often bypassed with encodings and variations: `..%2f`, double encoding `%252e%252e%252f`, `....//` (which becomes `../` once the inner `../` is stripped), backslashes on Windows servers, or an absolute path such as `/etc/passwd` that ignores the base folder entirely. In Python, `Path("docs") / "/etc/passwd"` is simply `/etc/passwd`, and the same is true of `os.path.join`.

The impact is reading, and sometimes writing, files the server can access: configuration with database passwords, source code, private keys, or other users' uploads.

## 13.2 File inclusion

In PHP applications, `include($_GET['page'])` is path traversal with a worse ending: the included file is executed as PHP. Local file inclusion (LFI) reads or runs files already on the server; remote file inclusion (RFI), now rare because PHP disables remote includes by default, runs code fetched from another server. DVWA's File Inclusion page demonstrates both.

## 13.3 Unrestricted file upload

Upload features go wrong in several ways:

- **Executable uploads.** If an uploaded file lands in a folder the web server serves and executes, such as a PHP application's web root, uploading a script gives the attacker code execution. Denylists of extensions fail because servers execute more extensions than developers remember: `.phtml`, `.php5`, `.phar` and others, depending on configuration.
- **Trusting the client.** The `Content-Type` header of an upload and the file's name are both chosen by the client. Changing `application/x-php` to `image/png` in Burp costs nothing.
- **Client-chosen paths.** Using the uploaded file's own name as its storage path allows path traversal through the file name and overwriting other files.
- **Stored XSS through files.** An uploaded `.html` or `.svg` file served from the main domain runs script in the site's origin when opened.
- **Resource exhaustion.** Huge files, or "decompression bombs" that expand enormously, consume disk and memory.
- **Parser exploits.** Image, document and video libraries have had serious vulnerabilities; processing untrusted files is itself a risk.

## 13.4 Zip slip

Archive formats store each member's path. A malicious archive contains members named `../../something`, and a naive extractor writes them outside the destination folder, overwriting configuration or code. The issue was catalogued across many libraries in 2018 under the name Zip Slip ([Snyk research](https://security.snyk.io/research/zip-slip-vulnerability)). Python's `zipfile.extractall` sanitises member names, but code that loops over members and writes them itself, as many importers do, must check each path.

## 13.5 Lab: traversal, a bypassable upload filter and zip slip

The Chapter 13 lab takes a storage folder so each test gets a fresh temporary directory. It has a document download, an avatar upload and a zip import.

```python
"""Chapter 13 lab: path traversal, unrestricted file upload and zip slip."""
import secrets
import zipfile
from pathlib import Path

from flask import Flask, abort, jsonify, request, send_file

ALLOWED_UPLOADS = {".png": b"\x89PNG\r\n\x1a\n", ".jpg": b"\xff\xd8\xff"}


def create_app(storage: Path, secure: bool = False) -> Flask:
    app = Flask(__name__)
    docs = storage / "docs"
    uploads = storage / "uploads"
    docs.mkdir(parents=True, exist_ok=True)
    uploads.mkdir(parents=True, exist_ok=True)
    (docs / "manual.txt").write_text("How to use the product.")

    @app.get("/download")
    def download():
        name = request.args.get("file", "")
        if secure:
            # FIX: resolve the final path and require it to stay inside docs/.
            target = (docs / name).resolve()
            if not target.is_relative_to(docs.resolve()) or not target.is_file():
                abort(404)
        else:
            target = docs / name  # VULNERABLE: "../" walks out of the folder
            if not target.is_file():
                abort(404)
        return send_file(target)

    @app.post("/avatar")
    def avatar():
        f = request.files["file"]
        if secure:
            ext = Path(f.filename or "").suffix.lower()
            head = f.stream.read(8)
            f.stream.seek(0)
            # FIX: allowlist the extension AND check the file's magic bytes,
            # then store it under a random name we choose.
            if ext not in ALLOWED_UPLOADS or not head.startswith(ALLOWED_UPLOADS[ext]):
                return jsonify(error="only PNG or JPEG images"), 400
            name = secrets.token_hex(16) + ext
        else:
            # VULNERABLE: a denylist that checks only the last extension, and the
            # client's own file name is used as the path.
            if (f.filename or "").lower().endswith((".php", ".exe")):
                return jsonify(error="forbidden type"), 400
            name = f.filename
        dest = uploads / name
        if secure and not dest.resolve().is_relative_to(uploads.resolve()):
            abort(400)
        f.save(dest)
        return jsonify(saved=name)

    @app.post("/import-zip")
    def import_zip():
        out = storage / "imported"
        out.mkdir(exist_ok=True)
        with zipfile.ZipFile(request.files["archive"].stream) as zf:
            if secure:
                # FIX: check every entry before extracting anything.
                for member in zf.infolist():
                    if not (out / member.filename).resolve().is_relative_to(out.resolve()):
                        return jsonify(error=f"unsafe path in archive: {member.filename}"), 400
            for member in zf.infolist():
                target = (out / member.filename).resolve()
                if not member.is_dir():
                    # VULNERABLE when not secure: entries like ../../x land outside out/.
                    target.parent.mkdir(parents=True, exist_ok=True)
                    target.write_bytes(zf.read(member))
        return jsonify(ok=True)

    return app
```

```python
import io
import zipfile

from labs.files import create_app


def test_path_traversal_reads_files_outside_the_folder(tmp_path):
    (tmp_path / "config.ini").write_text("db_password=lab-only")
    vulnerable = create_app(tmp_path, secure=False).test_client()
    assert vulnerable.get("/download?file=../config.ini").data == b"db_password=lab-only"

    fixed = create_app(tmp_path, secure=True).test_client()
    assert fixed.get("/download?file=../config.ini").status_code == 404
    assert fixed.get("/download?file=manual.txt").status_code == 200


def test_denylist_upload_bypass_and_client_chosen_path(tmp_path):
    vulnerable = create_app(tmp_path, secure=False).test_client()
    # .phtml is not on the denylist but many PHP servers execute it.
    resp = vulnerable.post("/avatar", data={"file": (io.BytesIO(b"<?php echo 1; ?>"), "shell.phtml")})
    assert resp.get_json()["saved"] == "shell.phtml"
    # The client's file name decides where the file goes.
    vulnerable.post("/avatar", data={"file": (io.BytesIO(b"x"), "../docs/manual.txt")})
    assert (tmp_path / "docs" / "manual.txt").read_bytes() == b"x"

    fixed = create_app(tmp_path, secure=True).test_client()
    assert fixed.post("/avatar", data={"file": (io.BytesIO(b"<?php ?>"), "shell.phtml")}).status_code == 400
    # A script renamed to .png fails the magic-byte check.
    assert fixed.post("/avatar", data={"file": (io.BytesIO(b"<?php ?>"), "cat.png")}).status_code == 400
    png = b"\x89PNG\r\n\x1a\n" + b"\x00" * 16
    saved = fixed.post("/avatar", data={"file": (io.BytesIO(png), "../../cat.png")}).get_json()["saved"]
    assert saved.endswith(".png") and "/" not in saved and len(saved) == 36


def evil_zip():
    buf = io.BytesIO()
    with zipfile.ZipFile(buf, "w") as zf:
        zf.writestr("readme.txt", "hello")
        zf.writestr("../../escaped.txt", "written outside the target folder")
    buf.seek(0)
    return buf


def test_zip_slip(tmp_path):
    store = tmp_path / "store"
    vulnerable = create_app(store, secure=False).test_client()
    vulnerable.post("/import-zip", data={"archive": (evil_zip(), "a.zip")})
    assert (tmp_path / "escaped.txt").exists()

    (tmp_path / "escaped.txt").unlink()
    fixed = create_app(store, secure=True).test_client()
    assert fixed.post("/import-zip", data={"archive": (evil_zip(), "a.zip")}).status_code == 400
    assert not (tmp_path / "escaped.txt").exists()


def test_fixed_zip_import_writes_nothing_from_a_bad_archive(tmp_path):
    fixed = create_app(tmp_path, secure=True).test_client()
    fixed.post("/import-zip", data={"archive": (evil_zip(), "a.zip")})
    assert not (tmp_path / "imported" / "readme.txt").exists()
```

1. **Traversal.** `../config.ini` walks out of `docs/` and reads a file next to it. The fix resolves the final path, following any `..` and symbolic links, and requires it to sit inside the documents folder.
2. **Upload bypass.** The denylist blocks `.php` but not `.phtml`. Worse, the client's own file name decides the storage path, so `../docs/manual.txt` overwrites the manual. The fix allowlists two image extensions, checks the file's first bytes against the expected signature (the "magic bytes"), and stores the file under a random name the server chooses.
3. **Zip slip.** An archive member named `../../escaped.txt` lands outside the import folder. The fix checks every member before extracting anything, so a bad archive writes nothing at all, which the last test confirms.

## 13.6 Practice targets

- **DVWA:** the File Inclusion page takes a `page` parameter; at Low it includes anything, at Medium it strips `../` and `http://` once (try the nested `....//` trick), and at High it requires the value to start with `file`. The File Upload page accepts a PHP file at Low, checks the client-supplied `Content-Type` at Medium, and checks the extension and image size at High.
- **Juice Shop:** has challenges for uploading files of a forbidden type and size, which teach you that its checks happen only in the browser, and for downloading confidential files from its `/ftp` folder, where a file-extension filter falls to an encoded null byte.
- **Web Security Academy:** the path traversal and file upload topics, including web shell upload through content-type restriction bypass, path traversal in the file name, and obfuscated extensions ([path traversal labs](https://portswigger.net/web-security/file-path-traversal), [file upload labs](https://portswigger.net/web-security/file-upload)).

## 13.7 The fixes in summary

- **Do not build paths from user input.** Map an ID to a file the server controls: `/download?id=7` looks up the stored path in a database. If a name must be used, resolve the path and check it stays inside the base folder.
- **Store uploads outside the web root,** ideally in object storage served from a separate domain, so nothing uploaded can ever run as code or as script in your origin.
- **Name files yourself** with random identifiers, and keep the original name only as metadata.
- **Allowlist types and check content.** Check extension and magic bytes, and for images consider re-encoding them, which removes embedded payloads.
- **Serve user files safely** with `Content-Disposition: attachment` for downloads, an accurate `Content-Type`, and `X-Content-Type-Options: nosniff` so browsers do not guess.
- **Limit size** at the web server and in the application, and limit total expanded size when extracting archives.
- **Validate every archive member** before writing anything, and refuse symbolic links inside archives.

The OWASP File Upload Cheat Sheet adds malware scanning and authentication considerations ([OWASP cheat sheet](https://cheatsheetseries.owasp.org/cheatsheets/File_Upload_Cheat_Sheet.html)).

## 13.8 Exercises

1. Try these against the vulnerable and fixed `/download` endpoints in the lab: an absolute path to the config file, `docs/../../config.ini` with the `docs/` prefix, and a URL-encoded `..%2Fconfig.ini`. Which work against the vulnerable version, and why does URL encoding make no difference in a query parameter?
2. Change the fixed avatar upload to also reject files larger than 2 MB, and write a test.
3. Why does checking magic bytes alone not make an upload safe if files are stored in a PHP web root? Describe a polyglot file in one sentence.
4. Write a short Python function `safe_join(base, name)` that returns a path inside `base` or raises `ValueError`, and test it with three traversal attempts.
5. An application lets users upload SVG profile pictures and serves them from `https://shop.example/avatars/`. What is the risk, and what are two fixes?
