import strawberry

from app.graphql.types.category import CategoryTreeType, CategoryType
from app.models.category import Category


@strawberry.type
class CategoryQueries:
    @strawberry.field
    async def categories(self) -> list[CategoryType]:
        cats = await Category.find(Category.is_active == True).sort("+sort_order").to_list()
        return [
            CategoryType(
                id=str(c.id),
                name=c.name,
                slug=c.slug,
                description=c.description,
                icon=c.icon,
                image=c.image,
                parent_id=str(c.parent_id) if c.parent_id else None,
                sort_order=c.sort_order,
                is_active=c.is_active,
                created_at=c.created_at,
            )
            for c in cats
        ]

    @strawberry.field
    async def category_tree(self) -> list[CategoryTreeType]:
        cats = await Category.find(Category.is_active == True).sort("+sort_order").to_list()
        by_parent: dict[str | None, list] = {}
        for c in cats:
            key = str(c.parent_id) if c.parent_id else None
            by_parent.setdefault(key, []).append(c)

        def build(parent_key: str | None) -> list[CategoryTreeType]:
            result = []
            for c in by_parent.get(parent_key, []):
                result.append(
                    CategoryTreeType(
                        id=str(c.id),
                        name=c.name,
                        slug=c.slug,
                        icon=c.icon,
                        image=c.image,
                        children=build(str(c.id)),
                    )
                )
            return result

        return build(None)
