import streamlit as st
import json
from pathlib import Path
import time

st.set_page_config(page_title="Smart Coffee Kiosk", layout="wide")

st.title("Smart Coffee Kiosk")
st.caption("Inventory & Order Management Dashboard")
st.divider()

#load inventory
json_file = Path("inventory.json")

if json_file.exists():
    with open(json_file, "r") as f:
        inventory = json.load(f)
else:
    inventory = [
        {"id": 1, "name": "Espresso", "price": 2.50, "stock": 40},
        {"id": 2, "name": "Latte", "price": 4.25, "stock": 25},
        {"id": 3, "name": "Cold Brew", "price": 3.75, "stock": 30},
        {"id": 4, "name": "Mocha", "price": 4.50, "stock": 20},
        {"id": 5, "name": "Blueberry Muffin", "price": 2.95, "stock": 18},
    ]

#load orders
orders_file = Path("orders.json")

if orders_file.exists():
    with open(orders_file, "r") as f:
        orders = json.load(f)
else:
    orders = []

next_order_id_number = len(orders) + 1

tab1, tab2, tab3, tab4 = st.tabs(["Place Order", "View Inventory", "Restock", "Manage Orders"])

# place order
with tab1:
    st.markdown("## Place an Order")

    active_now = 0
    for o in orders:
        if o["status"] == "Placed":
            active_now += 1
    st.caption(f"Active orders right now: {active_now}")

    with st.container(border=True):
        item_names = []
        for item in inventory:
            item_names.append(item["name"])

        selected_name = st.selectbox("Select Item", item_names, key="order_item")
        quantity = st.number_input("Quantity", min_value=1, step=1, key="order_qty")

        customer_name = st.text_input("Cutomer Name", placeholder="e.g. Alice", key="order_customer")

        # find selected item
        selected_item = None
        for item in inventory:
            if item["name"] == selected_name:
                selected_item = item
                break

        if selected_item:
            total_price = selected_item["price"] * quantity
            st.write(f"Item: {selected_item['name']}  |  Price Each: ${selected_item['price']:.2f}  |  Estimated Total: ${total_price:.2f}")
            st.caption(f"Stock available: {selected_item['stock']}")

        place_btn = st.button("Place Order", type="primary", use_container_width=True, key="place_order_btn")

    if place_btn:
        if not customer_name:
            st.warning("Please enter a customer name.")
        elif selected_item["stock"] < quantity:
            st.error(f"Out of Stock! Only {selected_item['stock']} left.")
        else:
            with st.spinner("Placing your order..."):
                time.sleep(2)

        #reduce stock
                for item in inventory:
                    if item["name"] == selected_name:
                        item["stock"] -= quantity
                        break

                total = selected_item["price"] * quantity

                # create order id
                new_order_id = "ORD" + str(next_order_id_number)
                next_order_id_number += 1

                new_order = {
                    "order_id": new_order_id,
                    "customer": customer_name,
                    "item": selected_name,
                    "quantity": quantity,
                    "total": round(total, 2),
                    "status": "Placed"
                }
                orders.append(new_order)

                # save inventory
                with open(json_file, "w") as f:
                    json.dump(inventory, f, indent=4)

                # save orders
                with open(orders_file, "w") as f:
                    json.dump(orders, f, indent=4)

                st.success(f"Order recorded for {customer_name}!")

                with st.expander("Order Receipt", expanded=True):
                    st.markdown(f"**Order ID:** {new_order['order_id']}")
                    st.markdown(f"**Customer:** {new_order['customer']}")
                    st.markdown(f"**Item:** {new_order['item']}")
                    st.markdown(f"**Quantity:** {new_order['quantity']}")
                    st.markdown(f"**Total:** ${new_order['total']:.2f}")
                    st.markdown(f"**Status:** {new_order['status']}")

# view inventory
with tab2:
    st.markdown("# View & Search Inventory")

    # calculate totals
    total_stock = 0
    for item in inventory:
        total_stock += item["stock"]

    total_value = 0
    for item in inventory:
        total_value += item["price"] * item["stock"]

    col_m1, col_m2, col_m3 = st.columns(3)
    with col_m1:
        st.metric("Total Units in Stock", total_stock)
    with col_m2:
        st.metric("Total Inventory Value", f"${total_value:.2f}")
    with col_m3:
        st.metric("Number of Items", total_stock)

    st.divider()

    search_query = st.text_input("Search by Name", placeholder="e.g. Latte", key="search_inventory")

    results = []
    for item in inventory:
        if search_query.strip().lower() in item["name"].lower():
            results.append(item)

    if not results:
        st.warning("No items found.")
    else:
        for item in results:
            with st.container(border=True):
                col1, col2, col3 = st.columns(3)
                with col1:
                    st.markdown(f"**{item['name']}**")
                with col2:
                    st.markdown(f"Price: **${item['price']:.2f}**")
                with col3:
                    if item["stock"] < 10:
                        st.markdown(f"Stock: **{item['stock']}** Low Stock")
                    else:
                        st.markdown(f"Stock: **{item['stock']}**")

#restock
with tab3:
    st.markdown("## Restock an Item")

    with st.container(border=True):
        restock_names = []
        for item in inventory:
            restock_names.append(item["name"])

        restock_selected = st.selectbox("Select Item to Restock", restock_names, key="restock_item")

        add_amount = st.number_input("Ammount to Add", min_value=1, step=1, key="restock_amount")

   
        restock_item = None
        for item in inventory:
            if item["name"] == restock_selected:
                restock_item = item
                break

        if restock_item:
            st.caption(f"Current stock: {restock_item['stock']} - After restock: {restock_item['stock'] + int(add_amount)}")

        restock_btn = st.button("Save Restock", type="primary", use_container_width=True, key="restock_btn")

    if restock_btn:
        with st.spinner("Updating stock..."):
            time.sleep(2)

            for item in inventory:
                if item["name"] == restock_selected:
                    item["stock"] += int(add_amount)
                    break

#save inventory
            with open(json_file, "w") as f:
                json.dump(inventory, f, indent=4)

            st.success(f"{restock_selected} stock updated!")


with tab4:
    st.markdown("## Manage Orders")

    active_orders = []
    for order in orders:
        if order["status"] == "Placed":
            active_orders.append(order)

    if not active_orders:
        st.info("No orders found.")
    else:
        st.dataframe(active_orders)

        st.divider()

        order_labels = []
        for order in active_orders:
            order_labels.append(order["order_id"] + " - " + order["customer"] + " (" + order["item"] + ")")

        selected_label = st.selectbox("Select Order to Cancel", order_labels, key="cancel_order_select")
        selected_order_id = selected_label.split(" - ")[0]

        cancel_btn = st.button("Cancel Order", type="primary", use_container_width=True, key="cancel_btn")

        if cancel_btn:
            with st.spinner("Cancelling order..."):
                time.sleep(2)

   
                for order in orders:
                    if order["order_id"] == selected_order_id:
                        order["status"] = "Cancelled"
                    
                        for item in inventory:
                            if item["name"] == order["item"]:
                                item["stock"] += order["quantity"]
                                break
                        break

                #save inventory
                with open(json_file, "w") as f:
                    json.dump(inventory, f, indent=4)

                #save orders
                with open(orders_file, "w") as f:
                    json.dump(orders, f, indent=4)

                st.success("Order Cancelled and Stock Refunded!")
                time.sleep(3)
                st.rerun()

with st.sidebar:
    st.markdown("## Kiosk Dashboard")
    st.divider()

    total_orders = len(orders)

    active_count = 0
    for o in orders:
        if o["status"] == "Placed":
            active_count += 1

    cancelled_count = 0
    for o in orders:
        if o["status"] == "Cancelled":
            cancelled_count += 1

    st.metric("Total Orders", total_orders)
    st.metric("Active Orders", active_count)
    st.metric("Cancelled Orders", cancelled_count)
    st.divider()
    st.caption("Smart Coffee Kiosk v1.0")
