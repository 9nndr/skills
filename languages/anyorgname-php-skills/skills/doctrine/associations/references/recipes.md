---
parent-skill: associations
purpose: recipes
layer: 2
load-when: Agent follows a step-by-step procedure within the skill
---
<!-- generated: do not edit — source: knowledge/atoms/doctrine/associations/ -->
<!-- schema: atomVersion=3 skillVersion=2 graphVersion=1 -->
<!-- compile: @php-skills/compiler v1.0.0 (deterministic build) -->

# Recipes: Doctrine Associations

## Recipe: Map Onetomany

1. On the child entity, map the owning side with
`#[ORM\ManyToOne(inversedBy: 'items')] #[ORM\JoinColumn(nullable: false)]` so it
holds the foreign key back to the parent.
   - Verify: The child table's migration includes the parent foreign-key column.
2. On the parent, map the inverse side with
`#[ORM\OneToMany(mappedBy: 'order', targetEntity: Item::class)]`, initialize the
collection to `new ArrayCollection()`, and add `addItem()/removeItem()` that keep
both sides in sync.
   - Verify: Adding an item through the helper sets the item's parent reference and appears in the collection.
3. In the list query that displays parents with their children, add
`->leftJoin('o.items', 'i')->addSelect('i')` so the whole graph loads in one
query instead of N+1 lazy loads.
   - Verify: A SQL log of the list endpoint shows a single joined query, not one query per parent.
