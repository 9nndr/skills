---
parent-skill: active-record
purpose: recipes
layer: 2
load-when: Agent follows a step-by-step procedure within the skill
---
<!-- generated: do not edit — source: knowledge/atoms/yii2/active-record/ -->
<!-- schema: atomVersion=3 skillVersion=2 graphVersion=1 -->
<!-- compile: @php-skills/compiler v1.0.0 (deterministic build) -->

# Recipes: Yii2 Active Record

## Recipe: Model With Relations

1. Create a class extending `yii\db\ActiveRecord`, implement `tableName()`, and declare validation in `rules()`.
   - Verify: `Model::find()->one()` returns a populated model.
2. Add a `getOrders()` method returning `$this->hasMany(Order::class, ['user_id' => 'id'])`.
   - Verify: `$user->orders` returns the related records.
3. Filter by bound input and eager-load: `User::find()->where(['status' => $input])->with('orders')->all()`.
   - Verify: The query runs a constant number of statements and rejects hostile input safely.
