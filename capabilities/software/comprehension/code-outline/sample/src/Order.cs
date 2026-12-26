namespace Shop;

public sealed class Order : IOrder
{
    // public void Old() {}
    public decimal Total(int tax)
    {
        if (tax > 0) { return 1; }
        return 0;
    }

    private static async Task<int> SaveAsync(Order o) => await Db.Save(o);
}
