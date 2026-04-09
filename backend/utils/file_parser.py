import io
import PyPDF2
import docx


def get_text(filename: str, content: bytes) -> str:
    suffix = filename.lower().rsplit(".", 1)[-1]

    if suffix == "txt":
        return content.decode("utf-8", errors="ignore")

    elif suffix == "pdf":
        reader = PyPDF2.PdfReader(io.BytesIO(content))
        pages = [page.extract_text() or "" for page in reader.pages]
        return "\n".join(pages)

    elif suffix == "docx":
        doc = docx.Document(io.BytesIO(content))
        paragraphs = [p.text for p in doc.paragraphs if p.text.strip()]
        return "\n".join(paragraphs)

    else:
        raise ValueError(f"不支持的文件类型: .{suffix}，仅支持 pdf / docx / txt")
