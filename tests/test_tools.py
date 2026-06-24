import pytest
from utils.file.file import infer_file_category, FileOps, File

def test_infer_file_category_pdf():
    assert infer_file_category("test.pdf") == ('document', '.pdf')

def test_infer_file_category_jpg():
    assert infer_file_category("image.jpg") == ('image', '.jpg')

def test_infer_file_category_unknown():
    assert infer_file_category("file.xyz") == ('default', '.xyz')

def test_infer_file_category_url():
    assert infer_file_category("http://example.com/file.pdf") == ('document', '.pdf')

def test_file_ops_download_dir():
    # 测试默认下载目录
    assert FileOps.DOWNLOAD_DIR == "/tmp"