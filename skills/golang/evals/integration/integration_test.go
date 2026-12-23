package integration

import (
	"context"
	"database/sql"
	"errors"
	"os"
	"path/filepath"
	"testing"
	"time"

	_ "github.com/jackc/pgx/v5/stdlib"
	_ "github.com/mattn/go-sqlite3"
	"github.com/redis/go-redis/v9"
)

func transaction(t *testing.T, driver, dsn string) {
	t.Helper()
	db, err := sql.Open(driver, dsn)
	if err != nil {
		t.Fatal(err)
	}
	t.Cleanup(func() {
		if err := db.Close(); err != nil {
			t.Error(err)
		}
	})
	db.SetMaxOpenConns(1)
	ctx, cancel := context.WithTimeout(t.Context(), 10*time.Second)
	defer cancel()
	if _, err = db.ExecContext(ctx, "CREATE TEMP TABLE ledger(id INTEGER PRIMARY KEY, amount INTEGER CHECK(amount>0))"); err != nil {
		t.Fatal(err)
	}
	tx, err := db.BeginTx(ctx, nil)
	if err != nil {
		t.Fatal(err)
	}
	defer func() {
		if e := tx.Rollback(); e != nil && !errors.Is(e, sql.ErrTxDone) {
			t.Error(e)
		}
	}()
	if _, err = tx.ExecContext(ctx, "INSERT INTO ledger VALUES(1,5)"); err != nil {
		t.Fatal(err)
	}
	if _, err = tx.ExecContext(ctx, "INSERT INTO ledger VALUES(2,-1)"); err == nil {
		t.Fatal("missing constraint failure")
	}
	if err = tx.Rollback(); err != nil {
		t.Fatal(err)
	}
	var n int
	if err = db.QueryRowContext(ctx, "SELECT COUNT(*) FROM ledger").Scan(&n); err != nil || n != 0 {
		t.Fatalf("count=%d err=%v", n, err)
	}
}
func TestSQLiteIntegration(t *testing.T) {
	transaction(t, "sqlite3", filepath.Join(t.TempDir(), "ledger.db"))
}
func TestPostgresIntegration(t *testing.T) {
	dsn := os.Getenv("TEST_DATABASE_URL")
	if dsn == "" {
		t.Skip("set TEST_DATABASE_URL to a test database")
	}
	transaction(t, "pgx", dsn)
}
func TestRedisIntegration(t *testing.T) {
	addr := os.Getenv("TEST_REDIS_ADDR")
	if addr == "" {
		t.Skip("set TEST_REDIS_ADDR to a disposable instance")
	}
	r := redis.NewClient(&redis.Options{Addr: addr})
	t.Cleanup(func() {
		if err := r.Close(); err != nil {
			t.Error(err)
		}
	})
	ctx, cancel := context.WithTimeout(t.Context(), 5*time.Second)
	defer cancel()
	key := "golang-eval:" + time.Now().UTC().Format(time.RFC3339Nano)
	for _, want := range []bool{true, false} {
		got, err := r.SetNX(ctx, key, "event", time.Minute).Result()
		if got != want || err != nil {
			t.Fatalf("SetNX=%v err=%v", got, err)
		}
	}
	if err := r.Del(ctx, key).Err(); err != nil {
		t.Fatal(err)
	}
}
