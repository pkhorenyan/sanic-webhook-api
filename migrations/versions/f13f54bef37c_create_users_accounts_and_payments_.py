from alembic import op
import sqlalchemy as sa
from passlib.hash import bcrypt

# revision identifiers, used by Alembic.
revision = 'f13f54bef37c'  # Уникальный ID ревизии
down_revision = None  # Предыдущая ревизия, None если это первая
branch_labels = None
depends_on = None

def upgrade():
    # Create users table
    op.create_table(
        'users',
        sa.Column('id', sa.Integer(), nullable=False),
        sa.Column('email', sa.String(), nullable=True),
        sa.Column('full_name', sa.String(), nullable=True),
        sa.Column('password_hash', sa.String(), nullable=True),
        sa.Column('role', sa.String(), nullable=True),
        sa.PrimaryKeyConstraint('id'),
        sa.UniqueConstraint('email')
    )
    # Create accounts table
    op.create_table(
        'accounts',
        sa.Column('id', sa.Integer(), nullable=False),
        sa.Column('user_id', sa.Integer(), nullable=True),
        sa.Column('balance', sa.Float(), nullable=True),
        sa.ForeignKeyConstraint(['user_id'], ['users.id']),
        sa.PrimaryKeyConstraint('id')
    )
    # Create payments table
    op.create_table(
        'payments',
        sa.Column('id', sa.Integer(), nullable=False),
        sa.Column('account_id', sa.Integer(), nullable=True),
        sa.Column('external_id', sa.String(), nullable=True),
        sa.Column('amount', sa.Float(), nullable=True),
        sa.ForeignKeyConstraint(['account_id'], ['accounts.id']),
        sa.PrimaryKeyConstraint('id'),
        sa.UniqueConstraint('external_id')
    )
    # Seed test data: Admin
    op.execute("""
        INSERT INTO users (email, full_name, password_hash, role)
        VALUES (
            'admin@test.com',
            'Test Admin',
            '{}',
            'admin'
        )
    """.format(bcrypt.hash("admin123")))
    # Seed test data: User
    op.execute("""
        INSERT INTO users (email, full_name, password_hash, role)
        VALUES (
            'user@test.com',
            'Test User',
            '{}',
            'user'
        )
    """.format(bcrypt.hash("user123")))
    # Seed test data: Accounts
    op.execute("""
        INSERT INTO accounts (user_id, balance)
        VALUES (1, 5000.0), (2, 1000.0)
    """)

def downgrade():
    op.drop_table('payments')
    op.drop_table('accounts')
    op.drop_table('users')