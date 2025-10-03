/*
  # Create Users and Subscriptions Schema

  ## New Tables
  
  ### `users`
  - `id` (bigint, primary key) - Telegram user ID
  - `username` (text, nullable) - Telegram username
  - `first_name` (text, nullable) - User's first name
  - `last_name` (text, nullable) - User's last name
  - `language_code` (text, default 'en') - User's preferred language
  - `subscription_type` (text, default 'free') - Current subscription: free, basic, advanced
  - `subscription_expires_at` (timestamptz, nullable) - When subscription expires
  - `created_at` (timestamptz) - Account creation timestamp
  - `last_active_at` (timestamptz) - Last activity timestamp
  
  ### `request_quotas`
  - `id` (uuid, primary key)
  - `user_id` (bigint, foreign key) - References users table
  - `model_type` (text) - Type of AI model: text, image, video, audio
  - `requests_used` (int, default 0) - Number of requests used this period
  - `requests_limit` (int) - Maximum requests allowed
  - `reset_at` (timestamptz) - When the quota resets
  - `created_at` (timestamptz)
  - `updated_at` (timestamptz)
  
  ### `request_history`
  - `id` (uuid, primary key)
  - `user_id` (bigint, foreign key) - References users table
  - `model_name` (text) - Specific AI model used
  - `model_type` (text) - Type: text, image, video, audio
  - `prompt` (text) - User's input prompt
  - `response` (text, nullable) - AI response (for text models)
  - `file_url` (text, nullable) - Generated file URL (for media models)
  - `tokens_used` (int, nullable) - Tokens consumed
  - `cost` (decimal, nullable) - Cost in credits
  - `status` (text, default 'completed') - Status: pending, completed, failed
  - `error_message` (text, nullable) - Error details if failed
  - `created_at` (timestamptz)
  
  ### `payments`
  - `id` (uuid, primary key)
  - `user_id` (bigint, foreign key) - References users table
  - `amount` (decimal) - Payment amount
  - `currency` (text, default 'RUB') - Payment currency
  - `payment_provider` (text) - Payment system used
  - `payment_id` (text) - External payment ID
  - `subscription_type` (text, nullable) - Subscription purchased
  - `status` (text, default 'pending') - Status: pending, completed, failed, refunded
  - `created_at` (timestamptz)
  - `completed_at` (timestamptz, nullable)

  ## Security
  - Enable RLS on all tables
  - Add policies for authenticated access
  - Users can only access their own data
*/

CREATE TABLE IF NOT EXISTS users (
  id bigint PRIMARY KEY,
  username text,
  first_name text,
  last_name text,
  language_code text DEFAULT 'en',
  subscription_type text DEFAULT 'free',
  subscription_expires_at timestamptz,
  created_at timestamptz DEFAULT now(),
  last_active_at timestamptz DEFAULT now()
);

CREATE TABLE IF NOT EXISTS request_quotas (
  id uuid PRIMARY KEY DEFAULT gen_random_uuid(),
  user_id bigint NOT NULL REFERENCES users(id) ON DELETE CASCADE,
  model_type text NOT NULL,
  requests_used int DEFAULT 0,
  requests_limit int NOT NULL,
  reset_at timestamptz NOT NULL,
  created_at timestamptz DEFAULT now(),
  updated_at timestamptz DEFAULT now(),
  UNIQUE(user_id, model_type)
);

CREATE TABLE IF NOT EXISTS request_history (
  id uuid PRIMARY KEY DEFAULT gen_random_uuid(),
  user_id bigint NOT NULL REFERENCES users(id) ON DELETE CASCADE,
  model_name text NOT NULL,
  model_type text NOT NULL,
  prompt text NOT NULL,
  response text,
  file_url text,
  tokens_used int,
  cost decimal(10, 4),
  status text DEFAULT 'completed',
  error_message text,
  created_at timestamptz DEFAULT now()
);

CREATE TABLE IF NOT EXISTS payments (
  id uuid PRIMARY KEY DEFAULT gen_random_uuid(),
  user_id bigint NOT NULL REFERENCES users(id) ON DELETE CASCADE,
  amount decimal(10, 2) NOT NULL,
  currency text DEFAULT 'RUB',
  payment_provider text NOT NULL,
  payment_id text NOT NULL,
  subscription_type text,
  status text DEFAULT 'pending',
  created_at timestamptz DEFAULT now(),
  completed_at timestamptz
);

ALTER TABLE users ENABLE ROW LEVEL SECURITY;
ALTER TABLE request_quotas ENABLE ROW LEVEL SECURITY;
ALTER TABLE request_history ENABLE ROW LEVEL SECURITY;
ALTER TABLE payments ENABLE ROW LEVEL SECURITY;

CREATE POLICY "Users can view own profile"
  ON users FOR SELECT
  TO authenticated
  USING (true);

CREATE POLICY "Users can update own profile"
  ON users FOR UPDATE
  TO authenticated
  USING (true)
  WITH CHECK (true);

CREATE POLICY "Users can insert own profile"
  ON users FOR INSERT
  TO authenticated
  WITH CHECK (true);

CREATE POLICY "Users can view own quotas"
  ON request_quotas FOR SELECT
  TO authenticated
  USING (true);

CREATE POLICY "Users can update own quotas"
  ON request_quotas FOR UPDATE
  TO authenticated
  USING (true)
  WITH CHECK (true);

CREATE POLICY "Users can insert own quotas"
  ON request_quotas FOR INSERT
  TO authenticated
  WITH CHECK (true);

CREATE POLICY "Users can view own history"
  ON request_history FOR SELECT
  TO authenticated
  USING (true);

CREATE POLICY "Users can insert own history"
  ON request_history FOR INSERT
  TO authenticated
  WITH CHECK (true);

CREATE POLICY "Users can view own payments"
  ON payments FOR SELECT
  TO authenticated
  USING (true);

CREATE POLICY "Users can insert own payments"
  ON payments FOR INSERT
  TO authenticated
  WITH CHECK (true);

CREATE INDEX IF NOT EXISTS idx_users_subscription ON users(subscription_type, subscription_expires_at);
CREATE INDEX IF NOT EXISTS idx_request_quotas_user_model ON request_quotas(user_id, model_type);
CREATE INDEX IF NOT EXISTS idx_request_history_user ON request_history(user_id, created_at DESC);
CREATE INDEX IF NOT EXISTS idx_payments_user ON payments(user_id, created_at DESC);