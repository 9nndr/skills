---
parent-skill: migrations
purpose: examples
layer: 2
load-when: Agent needs a concrete, contrastive code example
---
<!-- generated: do not edit — source: knowledge/atoms/yii2/migrations/ -->
<!-- schema: atomVersion=3 skillVersion=2 graphVersion=1 -->
<!-- compile: @php-skills/compiler v1.0.0 (deterministic build) -->

# Canonical Example: A reversible table migration with named constraints

_A migration creates an order table with a foreign key and a matching safeDown._

## GOOD

```php version=7.4
use yii\db\Migration;

final class m240101_000001_create_order_table extends Migration {
    public function safeUp() {
        $this->createTable('{{%order}}', [
            'id' => $this->primaryKey(),
            'user_id' => $this->integer()->notNull(),
            'total' => $this->decimal(10, 2)->notNull(),
        ]);
        $this->addForeignKey('fk_order_user', '{{%order}}', 'user_id', '{{%user}}', 'id', 'CASCADE');
    }
    public function safeDown() {
        $this->dropForeignKey('fk_order_user', '{{%order}}');
        $this->dropTable('{{%order}}');
    }
}
```

## BAD

```php version=7.4
// up() (no transaction) + raw SQL + no down => half-applied, non-portable, irreversible.
final class m240101_000001_create_order_table extends Migration {
    public function up() {
        $this->execute("CREATE TABLE `order` (id INT PRIMARY KEY, total DECIMAL) ENGINE=InnoDB");
        $this->execute("ALTER TABLE `order` ADD FOREIGN KEY (user_id) REFERENCES user(id)");
    }
    public function down() { return false; }
}
```

## WHY

safeUp/safeDown run transactionally where supported, the schema builder keeps types portable, and the named foreign key lets safeDown drop it deterministically. The wrong version uses up() (no rollback on failure), embeds MySQL-only DDL, relies on an auto-named constraint, and returns false from down() so it can never be reverted.
