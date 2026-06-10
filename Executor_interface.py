class ExecutorInterface:
    def preview_orders(self, orders_df):
        raise NotImplementedError("preview_orders must be implemented by executor.")

    def submit_orders(self, orders_df):
        raise NotImplementedError("submit_orders must be implemented by executor.")