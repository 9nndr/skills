---
parent-skill: active-record
purpose: examples
layer: 2
load-when: Agent needs a concrete, contrastive code example
---
<!-- generated: do not edit — source: knowledge/atoms/yii2/active-record/ -->
<!-- schema: atomVersion=3 skillVersion=2 graphVersion=1 -->
<!-- compile: @php-skills/compiler v1.0.0 (deterministic build) -->

# Canonical Example: Filter by user input with parameter binding and eager loading

_A listing filters users by a status from the request and shows each user's orders._

## GOOD

```php version=7.4
$status = Yii::$app->request->get('status');
$users = User::find()
    ->where(['status' => $status])   // bound parameter, safe
    ->with('orders')                  // eager-load, no N+1
    ->all();
foreach ($users as $user) {
    echo count($user->orders);        // already loaded
}
```

## BAD

```php version=7.4
$status = Yii::$app->request->get('status');
// String interpolation => SQL injection; lazy relation => N+1.
$users = User::find()->where("status = '$status'")->all();
foreach ($users as $user) {
    echo count($user->orders);        // one query per user
}
```

## WHY

The hash condition binds $status as a parameter, so hostile input cannot alter the SQL, and with('orders') eager-loads the relation to avoid N+1 queries. The wrong version interpolates $status straight into the SQL (injection) and lazy-loads orders inside the loop (a query per user).
