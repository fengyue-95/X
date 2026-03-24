"""验证 Mongo 原始资料归档文档结构。"""

from control_tower_api.memory.mongo_archive import MongoRawArchive


class FakeMongoCollection:
    """占位集合对象，当前测试只验证文档封装结构。"""

    pass


def test_mongo_archive_wraps_raw_material_document() -> None:
    """归档原始网页或截图时必须保留 kind/task/content 这几个主字段。"""
    archive = MongoRawArchive(FakeMongoCollection())

    document = archive.build_document(
        kind="browser_snapshot",
        task_id="task-1",
        content={"url": "https://example.com"},
    )

    assert document["kind"] == "browser_snapshot"
    assert document["task_id"] == "task-1"
    assert document["content"]["url"] == "https://example.com"
