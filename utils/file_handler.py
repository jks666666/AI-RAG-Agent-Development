import os,hashlib
from utils.logger_handler import logger
from langchain_core.documents import Document
from langchain_community.document_loaders import PyPDFLoader,TextLoader

# 获取文件的md5的十六进制值
def get_file_md5_hex(file_path: str):
    if not os.path.exists(file_path):
        logger.error(f"[md5计算]文件{file_path}不存在")

    if not os.path.isfile(file_path):
        logger.error(f"[md5计算]路径{file_path}不是文件")

    md5_obj = hashlib.md5()

    chunk_size = 4096 # 4KB,避免文件过大导致内存溢出
    # 循环读取文件
    try:
        with open(file_path, "rb") as f:
            chunk = f.read(chunk_size)
            while chunk:
                md5_obj.update(chunk)
                chunk = f.read(chunk_size)
            # 返回md5
            md5_hex = md5_obj.hexdigest()
            return md5_hex
    except Exception as e:
        logger.error(f"[md5计算]文件{file_path}读取错误:{e}")
        return  None



# 返回文件夹内的文件列表（允许的文件后缀）
def listdir_with_allowed_type(path: str, allowed_type:tuple[str]):
    files = []

    if not os.path.isdir(path):
        logger.error(f"[listdir_with_allowed_type]{path}不是文件夹")
        return allowed_type

    for f in os.listdir(path):
        if f.endswith(allowed_type):
            files.append(os.path.join(path, f))

    return tuple(files)


def pdf_loader(filepath:str,passwd=None) -> list[Document]:
    return PyPDFLoader(filepath,passwd).load()



def txt_loader(filepath:str) -> list[Document]:
    return TextLoader(filepath,encoding="utf-8").load()

