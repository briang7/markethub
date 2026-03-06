// ---------------------------------------------------------------------------
// Vendor
// ---------------------------------------------------------------------------

export const CREATE_VENDOR = `
  mutation CreateVendor($input: CreateVendorInput!) {
    createVendor(input: $input) {
      id
      userId
      storeName
      slug
      description
      logo
      banner
      status
      rating
      totalSales
      totalRevenue
      createdAt
    }
  }
`

export const UPDATE_VENDOR = `
  mutation UpdateVendor(
    $storeName: String
    $description: String
    $logo: String
    $banner: String
  ) {
    updateVendor(
      storeName: $storeName
      description: $description
      logo: $logo
      banner: $banner
    ) {
      id
      userId
      storeName
      slug
      description
      logo
      banner
      status
      rating
      totalSales
      totalRevenue
      createdAt
    }
  }
`

// ---------------------------------------------------------------------------
// Product
// ---------------------------------------------------------------------------

export const CREATE_PRODUCT = `
  mutation CreateProduct($input: CreateProductInput!) {
    createProduct(input: $input) {
      id
      name
      slug
      description
      shortDescription
      vendorId
      vendorName
      categoryId
      categoryName
      images
      price
      compareAtPrice
      variants {
        name
        sku
        price
        compareAtPrice
        stock
        attributes
      }
      stock
      sku
      tags
      status
      rating
      reviewCount
      isFeatured
      createdAt
      updatedAt
    }
  }
`

export const UPDATE_PRODUCT = `
  mutation UpdateProduct($input: UpdateProductInput!) {
    updateProduct(input: $input) {
      id
      name
      slug
      description
      shortDescription
      vendorId
      vendorName
      categoryId
      categoryName
      images
      price
      compareAtPrice
      variants {
        name
        sku
        price
        compareAtPrice
        stock
        attributes
      }
      stock
      sku
      tags
      status
      rating
      reviewCount
      isFeatured
      createdAt
      updatedAt
    }
  }
`

export const PUBLISH_PRODUCT = `
  mutation PublishProduct($id: PyObjectId!) {
    publishProduct(id: $id)
  }
`

export const ARCHIVE_PRODUCT = `
  mutation ArchiveProduct($id: PyObjectId!) {
    archiveProduct(id: $id)
  }
`

// ---------------------------------------------------------------------------
// Cart
// ---------------------------------------------------------------------------

export const ADD_TO_CART = `
  mutation AddToCart($productId: PyObjectId!, $quantity: Int!, $variantName: String!) {
    addToCart(productId: $productId, quantity: $quantity, variantName: $variantName) {
      items {
        productId
        productName
        productImage
        variantName
        price
        quantity
        stock
      }
      subtotal
      itemCount
    }
  }
`

export const UPDATE_CART_QUANTITY = `
  mutation UpdateCartQuantity($productId: PyObjectId!, $quantity: Int!, $variantName: String!) {
    updateCartQuantity(productId: $productId, quantity: $quantity, variantName: $variantName) {
      items {
        productId
        productName
        productImage
        variantName
        price
        quantity
        stock
      }
      subtotal
      itemCount
    }
  }
`

export const REMOVE_FROM_CART = `
  mutation RemoveFromCart($productId: PyObjectId!, $variantName: String!) {
    removeFromCart(productId: $productId, variantName: $variantName) {
      items {
        productId
        productName
        productImage
        variantName
        price
        quantity
        stock
      }
      subtotal
      itemCount
    }
  }
`

export const CLEAR_CART = `
  mutation ClearCart {
    clearCart
  }
`

// ---------------------------------------------------------------------------
// Order
// ---------------------------------------------------------------------------

export const CREATE_ORDER = `
  mutation CreateOrder($shippingAddress: ShippingAddressInput!) {
    createOrder(shippingAddress: $shippingAddress) {
      id
      userId
      orderNumber
      items {
        productId
        productName
        productImage
        variantName
        vendorId
        quantity
        price
        total
      }
      subtotal
      shippingCost
      tax
      total
      status
      shippingAddress {
        firstName
        lastName
        street
        city
        state
        zipCode
        country
        phone
      }
      trackingNumber
      createdAt
      updatedAt
    }
  }
`

export const UPDATE_ORDER_STATUS = `
  mutation UpdateOrderStatus($orderId: String!, $status: String!, $trackingNumber: String) {
    updateOrderStatus(orderId: $orderId, status: $status, trackingNumber: $trackingNumber) {
      id
      userId
      orderNumber
      items {
        productId
        productName
        productImage
        variantName
        vendorId
        quantity
        price
        total
      }
      subtotal
      shippingCost
      tax
      total
      status
      shippingAddress {
        firstName
        lastName
        street
        city
        state
        zipCode
        country
        phone
      }
      trackingNumber
      createdAt
      updatedAt
    }
  }
`

// ---------------------------------------------------------------------------
// Review
// ---------------------------------------------------------------------------

export const CREATE_REVIEW = `
  mutation CreateReview($input: CreateReviewInput!) {
    createReview(input: $input) {
      id
      userId
      userName
      productId
      rating
      title
      comment
      createdAt
    }
  }
`

// ---------------------------------------------------------------------------
// Wishlist
// ---------------------------------------------------------------------------

export const TOGGLE_WISHLIST = `
  mutation ToggleWishlist($productId: PyObjectId!) {
    toggleWishlist(productId: $productId)
  }
`
