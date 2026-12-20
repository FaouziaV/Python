
IF OBJECT_ID('dbo.vw_learner_progress', 'V') IS NOT NULL DROP VIEW dbo.vw_learner_progress;
IF OBJECT_ID('dbo.vw_order_summary', 'V') IS NOT NULL DROP VIEW dbo.vw_order_summary;
IF OBJECT_ID('dbo.usp_PlaceOrder', 'P') IS NOT NULL DROP PROCEDURE dbo.usp_PlaceOrder;
IF OBJECT_ID('dbo.usp_TransferFunds', 'P') IS NOT NULL DROP PROCEDURE dbo.usp_TransferFunds;
GO

IF OBJECT_ID('dbo.Orders', 'U') IS NOT NULL DROP TABLE dbo.Orders;
IF OBJECT_ID('dbo.ProductStock', 'U') IS NOT NULL DROP TABLE dbo.ProductStock;
IF OBJECT_ID('dbo.BankAccount', 'U') IS NOT NULL DROP TABLE dbo.BankAccount;
IF OBJECT_ID('dbo.LearnerProgress', 'U') IS NOT NULL DROP TABLE dbo.LearnerProgress;
IF OBJECT_ID('dbo.Learner', 'U') IS NOT NULL DROP TABLE dbo.Learner;
GO

CREATE TABLE dbo.ProductStock (
    product_id INT PRIMARY KEY,
    product_name NVARCHAR(100) NOT NULL,
    available_qty INT NOT NULL CHECK (available_qty >= 0),
    unit_price DECIMAL(12,2) NOT NULL CHECK (unit_price >= 0)
);
CREATE TABLE dbo.Orders (
    order_id INT IDENTITY(1,1) PRIMARY KEY,
    customer_name NVARCHAR(100) NOT NULL,
    product_id INT NOT NULL REFERENCES dbo.ProductStock(product_id),
    quantity INT NOT NULL CHECK (quantity > 0),
    status NVARCHAR(20) NOT NULL,
    total_amount DECIMAL(12,2) NOT NULL,
    created_at DATETIME2 NOT NULL DEFAULT SYSUTCDATETIME()
);
INSERT INTO dbo.ProductStock(product_id, product_name, available_qty, unit_price)
VALUES (1, 'Keyboard', 30, 1200.00), (2, 'Mouse', 50, 650.00);

CREATE OR ALTER PROCEDURE dbo.usp_PlaceOrder
    @CustomerName NVARCHAR(100),
    @ProductId INT,
    @Quantity INT
AS
BEGIN
    SET NOCOUNT ON;
    SET XACT_ABORT ON;
    BEGIN TRY
        BEGIN TRANSACTION;
        DECLARE @Stock INT, @Price DECIMAL(12,2);
        SELECT @Stock = available_qty, @Price = unit_price
        FROM dbo.ProductStock WITH (UPDLOCK, ROWLOCK)
        WHERE product_id = @ProductId;

        IF @Stock IS NULL
        BEGIN
            ROLLBACK;
            SELECT CAST(NULL AS INT) AS order_id, 'PRODUCT_NOT_FOUND' AS status,
                   'Product does not exist' AS message;
            RETURN;
        END;
        IF @Stock < @Quantity
        BEGIN
            ROLLBACK;
            SELECT CAST(NULL AS INT) AS order_id, 'INSUFFICIENT_STOCK' AS status,
                   'Requested quantity exceeds available stock' AS message;
            RETURN;
        END;

        UPDATE dbo.ProductStock
        SET available_qty = available_qty - @Quantity
        WHERE product_id = @ProductId;

        INSERT dbo.Orders(customer_name, product_id, quantity, status, total_amount)
        VALUES (@CustomerName, @ProductId, @Quantity, 'PLACED', @Price * @Quantity);

        DECLARE @NewOrderId INT = SCOPE_IDENTITY();
        COMMIT;
        SELECT @NewOrderId AS order_id, 'SUCCESS' AS status, 'Order placed' AS message;
    END TRY
    BEGIN CATCH
        IF XACT_STATE() <> 0 ROLLBACK;
        THROW;
    END CATCH;
END;
GO

CREATE OR ALTER VIEW dbo.vw_order_summary AS
SELECT o.order_id, o.customer_name, p.product_name, o.quantity,
       o.status, o.total_amount, o.created_at
FROM dbo.Orders AS o
JOIN dbo.ProductStock AS p ON p.product_id = o.product_id;
GO

CREATE TABLE dbo.BankAccount (
    account_id INT PRIMARY KEY,
    account_holder NVARCHAR(100) NOT NULL,
    balance DECIMAL(18,2) NOT NULL CHECK (balance >= 0)
);
INSERT dbo.BankAccount(account_id, account_holder, balance)
VALUES (1001, 'Asha', 10000.00), (1002, 'Bala', 5000.00);

CREATE OR ALTER PROCEDURE dbo.usp_TransferFunds
    @SourceId INT,
    @DestinationId INT,
    @Amount DECIMAL(18,2),
    @Status NVARCHAR(30) OUTPUT
AS
BEGIN
    SET NOCOUNT ON;
    SET XACT_ABORT ON;
    BEGIN TRY
        IF @Amount <= 0
        BEGIN
            SET @Status = 'INVALID_AMOUNT';
            RETURN;
        END;
        IF NOT EXISTS (SELECT 1 FROM dbo.BankAccount WHERE account_id=@SourceId)
           OR NOT EXISTS (SELECT 1 FROM dbo.BankAccount WHERE account_id=@DestinationId)
        BEGIN
            SET @Status = 'ACCOUNT_NOT_FOUND';
            RETURN;
        END;

        UPDATE dbo.BankAccount WITH (UPDLOCK, ROWLOCK)
        SET balance = balance - @Amount
        WHERE account_id = @SourceId AND balance >= @Amount;
        IF @@ROWCOUNT <> 1
        BEGIN
            SET @Status = 'INSUFFICIENT_FUNDS';
            RETURN;
        END;

        UPDATE dbo.BankAccount
        SET balance = balance + @Amount
        WHERE account_id = @DestinationId;
        SET @Status = 'SUCCESS';
    END TRY
    BEGIN CATCH
        SET @Status = 'FAILED';
        THROW;
    END CATCH;
END;
GO

CREATE TABLE dbo.Learner (
    learner_id INT PRIMARY KEY,
    learner_name NVARCHAR(100) NOT NULL
);
CREATE TABLE dbo.LearnerProgress (
    progress_id INT IDENTITY PRIMARY KEY,
    learner_id INT NOT NULL REFERENCES dbo.Learner(learner_id),
    course_id NVARCHAR(30) NOT NULL,
    progress_percent DECIMAL(5,2) NOT NULL CHECK (progress_percent BETWEEN 0 AND 100),
    last_accessed DATETIME2 NOT NULL DEFAULT SYSUTCDATETIME()
);
INSERT dbo.Learner(learner_id, learner_name)
VALUES (1, 'Asha'), (2, 'Bala'), (3, 'Charan');
INSERT dbo.LearnerProgress(learner_id, course_id, progress_percent)
VALUES (1, 'PY101', 75), (2, 'PY101', 92), (3, 'DB201', 40);

CREATE OR ALTER VIEW dbo.vw_learner_progress AS
SELECT l.learner_id, l.learner_name, p.course_id,
       p.progress_percent, p.last_accessed
FROM dbo.Learner AS l
JOIN dbo.LearnerProgress AS p ON p.learner_id = l.learner_id;
GO
