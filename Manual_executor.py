from Executor_interface import ExecutorInterface


class ManualExecutor(ExecutorInterface):
    def preview_orders(self, orders_df):
        print("\nManual execution mode.")
        print("Orders are generated but not submitted to any broker.")
        return orders_df

    def submit_orders(self, orders_df):
        print("\nSubmit not available in manual mode.")
        print("Use the order list CSV for manual paper entry.")
        return None