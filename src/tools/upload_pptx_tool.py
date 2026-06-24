"""
上传 PPTX 到对象存储工具
"""
import os
from langchain.tools import tool
from coze_coding_utils.log.write_log import request_context
from coze_coding_utils.runtime_ctx.context import new_context


@tool
def upload_pptx(pptx_path: str) -> str:
    """
    将 PPTX 文件上传到对象存储并返回下载链接。

    Args:
        pptx_path: PPTX 文件的完整路径

    Returns:
        文件下载链接（24小时有效）
    """
    ctx = request_context.get() or new_context(method="upload_pptx")

    if not os.path.exists(pptx_path):
        return f"文件不存在: {pptx_path}"

    try:
        from coze_coding_dev_sdk.s3 import S3SyncStorage

        storage = S3SyncStorage(
            endpoint_url=os.getenv("COZE_BUCKET_ENDPOINT_URL"),
            access_key="",
            secret_key="",
            bucket_name=os.getenv("COZE_BUCKET_NAME"),
            region="cn-beijing",
        )

        # 生成文件名
        filename = os.path.basename(pptx_path)

        # 上传文件
        with open(pptx_path, "rb") as f:
            key = storage.upload_file(
                file_content=f.read(),
                file_name=filename,
                content_type="application/vnd.openxmlformats-officedocument.presentationml.presentation",
            )

        # 生成下载链接
        url = storage.generate_presigned_url(key=key, expire_time=86400)
        return f"上传成功！\n下载链接（24小时有效）: {url}"

    except Exception as e:
        return f"上传失败: {str(e)}"
